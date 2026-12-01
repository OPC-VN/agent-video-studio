/**
 * Capture a prepared map job with the existing Chrome, Puppeteer and FFmpeg.
 * Usage: node capture-map.mjs JOB MAPLIBRE_JS OUTPUT_DIR [--stills]
 * Takes live viewport imagery from the provider selected in the job. No tile export.
 */
import {createServer} from 'node:http';
import {readFile, mkdir, writeFile} from 'node:fs/promises';
import {join, dirname, resolve} from 'node:path';
import {once} from 'node:events';
import {spawn} from 'node:child_process';
import {chromePath, loadPuppeteer, LAUNCH_ARGS} from '../../../assets/real-estate/location/_paths.mjs';

const [jobPath, libraryPath, out, mode] = process.argv.slice(2);
if (!jobPath || !libraryPath || !out || (mode && mode !== '--stills')) {
  process.stderr.write('Usage: node capture-map.mjs JOB MAPLIBRE_JS OUTPUT_DIR [--stills]\n');
  process.exit(2);
}
const job = JSON.parse(await readFile(jobPath,'utf8'));
if (job.borderFile) {
  const geometry = JSON.parse(await readFile(resolve(dirname(jobPath),job.borderFile),'utf8'));
  const rings=geometry.type==='Polygon' ? [geometry.coordinates[0]] : geometry.coordinates.map(p=>p[0]);
  job.border={type:'MultiLineString',coordinates:rings};
}
const html=await readFile(new URL('../../../assets/real-estate/short-map/map.html',import.meta.url));
const library=await readFile(libraryPath);
await mkdir(out,{recursive:true});
const server=createServer((req,res)=>{
  if (req.url==='/') res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}).end(html);
  else if (req.url==='/maplibre.js') res.writeHead(200,{'Content-Type':'application/javascript'}).end(library);
  else res.writeHead(404).end();
});
server.listen(0,'127.0.0.1');
await once(server,'listening');
let browser;
let encoder;
let completion;
try {
  browser=await loadPuppeteer().launch({
    executablePath:chromePath(),headless:true,
    args:[...LAUNCH_ARGS,'--use-angle=swiftshader','--disable-background-timer-throttling'],
    defaultViewport:{width:job.width,height:job.height,deviceScaleFactor:1},
  });
  const [page]=await browser.pages();
  page.on('pageerror',error=>process.stderr.write(String(error)+'\n'));
  page.on('requestfailed',request=>process.stderr.write(request.failure().errorText+' '+request.url()+'\n'));
  const response=await page.goto('http://127.0.0.1:'+server.address().port+'/',{waitUntil:'load'});
  const state=await page.evaluate(()=>({url:location.href, init:typeof window.init, maplibre:typeof window.maplibregl, scripts:document.scripts.length, title:document.title, body:document.body?.textContent.slice(0,140)}));
  if (state.init!=='function') throw new Error('Capture page failed to initialize: '+JSON.stringify({status:response?.status(),...state}));
  await page.evaluate(data=>window.init(data),job);
  const frames=mode ? job.beats.map(b=>Math.round((b.start+b.end)*job.fps/2))
    : Array.from({length:Math.round(job.duration*job.fps)},(_,i)=>i);
  if (!mode) {
    encoder=spawn(process.env.FFMPEG_BIN || 'ffmpeg',[
      '-hide_banner','-loglevel','error','-n','-f','image2pipe','-framerate',String(job.fps),
      '-c:v','mjpeg','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','17',
      '-pix_fmt','yuv420p','-movflags','+faststart',join(out,'map.mp4'),
    ],{stdio:['pipe','ignore','inherit'],windowsHide:true});
    completion=once(encoder,'close');
    completion.catch(()=>{});
    encoder.stdin.on('error',()=>{});
  }
  const positions=[];
  for (const [i,frame] of frames.entries()) {
    const {data,points}=await page.evaluate(t=>window.captureFrame(t),frame/job.fps);
    const jpeg=Buffer.from(data,'base64');
    if (!data || jpeg.length<2500)throw new Error('Empty image at frame '+frame);
    if (mode) {
      await writeFile(join(out,'beat-'+String(i+1).padStart(2,'0')+'.jpg'),jpeg,{flag:'wx'});
    } else {
      if (encoder.exitCode!==null || encoder.stdin.destroyed)throw new Error('FFmpeg exited during frame capture');
      if (!encoder.stdin.write(jpeg))await once(encoder.stdin,'drain');
    }
    positions.push(points);
    if (i%120===0)process.stdout.write('Map frames: '+(i+1)+'/'+frames.length+'\n');
  }
  if (encoder) {
    encoder.stdin.end();
    const [code]=await completion;
    if(code!==0)throw new Error('FFmpeg exit '+code);
  }
  await writeFile(join(out,mode?'still-positions.json':'positions.json'),JSON.stringify({
    fps:job.fps,width:job.width,height:job.height,frames,positions,
  })+'\n',{flag:'wx'});
} finally {
  if (encoder && encoder.exitCode===null) {
    encoder.stdin.destroy();
    encoder.kill();
  }
  if (browser)await browser.close();
  server.close();
}
