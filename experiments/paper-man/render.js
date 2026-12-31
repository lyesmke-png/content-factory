const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const srv=http.createServer((q,s)=>{const f=path.join(__dirname,q.url=='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html'});s.end(fs.readFileSync(f))}).listen(8123);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:720,height:1280}});p.on('console',m=>/error/i.test(m.type())&&console.log(m.text()));p.on('pageerror',e=>console.log(e.message));
await p.goto('http://localhost:8123/');await p.waitForFunction('window.ready',{timeout:20000});
const out=process.argv[2];fs.mkdirSync(out,{recursive:true});const ts=process.argv[3]=='all'?[...Array(138).keys()].map(i=>i/12):process.argv.slice(3).map(Number);
let i=0;for(const t of ts){const d=await p.evaluate(t=>{frame(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},t);fs.writeFileSync(`${out}/${String(i++).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
await b.close();srv.close()})()
