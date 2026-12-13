import {readFile,writeFile,rename,unlink} from 'node:fs/promises';
import {resolve} from 'node:path';
import {timingSafeEqual,randomUUID} from 'node:crypto';
import {allow} from './services.js';
const max=5*1024*1024;
const page=await readFile(new URL('./resume-editor.html',import.meta.url));
function local(req){return !process.env.VERCEL && ['127.0.0.1','::1','::ffff:127.0.0.1'].includes(req.socket?.remoteAddress) && /^(localhost|127\.0\.0\.1|\[::1\])(?::\d+)?$/i.test(req.headers.host||'');}
function equal(a,b){const x=Buffer.from(a),y=Buffer.from(b);return x.length===y.length&&timingSafeEqual(x,y);}
async function replace(path,bytes){const temp=path+'.'+randomUUID()+'.tmp';try{await writeFile(temp,bytes,{flag:'wx'});await rename(temp,path);}finally{await unlink(temp).catch(()=>{});}}
let writing=false;
export async function resumeEditor(req,res){
 const send=(status,body)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(body));};
 if(!local(req))return send(404,{error:'Not found.'});
 if(req.method==='GET'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Frame-Options':'DENY','X-Content-Type-Options':'nosniff'});return res.end(page);}
 if(req.method!=='POST')return send(405,{error:'Method not allowed.'});
 if(req.headers.origin!==`http://${req.headers.host}`)return send(403,{error:'Use the local editor page.'});
 const password=process.env.RESUME_ADMIN_PASSWORD||'';
 if(password.length<12)return send(503,{error:'Set RESUME_ADMIN_PASSWORD (at least 12 characters) in .env and restart the server.'});
 if(!allow('resume-owner:'+req.socket.remoteAddress,6))return send(429,{error:'Too many attempts. Wait one minute.'});
 if(!equal(String(req.headers['x-resume-password']||''),password))return send(401,{error:'Incorrect owner password.'});
 if(req.headers['content-type']!=='application/pdf')return send(415,{error:'Choose a PDF file.'});
 if(Number(req.headers['content-length'])>max)return send(413,{error:'PDF must be 5 MB or smaller.'});
 if(writing)return send(409,{error:'Another update is in progress.'});
 writing=true;
 try{let size=0;const chunks=[];for await(const chunk of req){size+=chunk.length;if(size>max){return send(413,{error:'PDF must be 5 MB or smaller.'});}chunks.push(chunk);}const bytes=Buffer.concat(chunks);if(!/^%PDF-\d\.\d/.test(bytes.subarray(0,12).toString('ascii'))||!bytes.subarray(-2048).toString('latin1').includes('%%EOF'))return send(400,{error:'File does not look like a complete PDF.'});
 // The source PDF is canonical; dist is served immediately by the offline server.
 const source=resolve('public/Mallikarjun_Resume.pdf'),dest=resolve('dist/Mallikarjun_Resume.pdf');const old=await readFile(source);await replace(source,bytes);try{await replace(dest,bytes);}catch(e){if(e.code!=='ENOENT'){await replace(source,old);throw e;}}
 return send(200,{ok:true,message:'Resume updated. Both resume buttons now use your new PDF.'});
 }catch{return send(500,{error:'Could not save the PDF. Check folder permissions and retry.'});}finally{writing=false;}
}
