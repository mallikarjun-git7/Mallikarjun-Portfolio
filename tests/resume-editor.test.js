import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp, mkdir, writeFile, readFile, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
const serverPath=resolve('server/index.js');
const original=await readFile('public/Mallikarjun_Resume.pdf');
test('local resume editor: authentication, origin, validation, persistent replacement and retrieval', async()=>{
 const root=await mkdtemp(join(tmpdir(),'resume-editor-'));const password='test-only-password-2026';const port=4193;const base=`http://127.0.0.1:${port}`;
 for(const dir of ['public','dist']){await mkdir(join(root,dir));await writeFile(join(root,dir,'Mallikarjun_Resume.pdf'),original);}
 const child=spawn(process.execPath,[serverPath],{cwd:root,env:{...process.env,PORT:String(port),HOST:'127.0.0.1',RESUME_ADMIN_PASSWORD:password,VERCEL:''}});
 try{await Promise.race([once(child.stdout,'data'),once(child,'exit').then(()=>{throw Error('Server stopped');}),new Promise((_,reject)=>setTimeout(()=>reject(Error('Startup timeout')),3000).unref())]);
 const submit=(body,headers={})=>fetch(base+'/resume-editor',{method:'POST',headers:{Origin:base,'Content-Type':'application/pdf','X-Resume-Password':password,...headers},body});
 assert.equal((await fetch(base+'/resume-editor')).status,200);
 assert.equal((await submit(original,{'X-Resume-Password':'wrong'})).status,401);
 assert.equal((await submit(original,{Origin:'https://example.org'})).status,403);
 assert.equal((await submit(Buffer.from('Not a PDF'))).status,400);
 assert.equal((await submit(Buffer.alloc(5*1024*1024+1))).status,413);
 assert.deepEqual(await readFile(join(root,'public/Mallikarjun_Resume.pdf')),original);
 // Append legal trailing whitespace to distinguish the replacement from the source bytes.
 const next=Buffer.concat([original,Buffer.from('\n')]);
 assert.equal((await submit(next)).status,200);
 assert.deepEqual(await readFile(join(root,'public/Mallikarjun_Resume.pdf')),next);
 assert.deepEqual(await readFile(join(root,'dist/Mallikarjun_Resume.pdf')),next);
 const response=await fetch(base+'/Mallikarjun_Resume.pdf');assert.equal(response.headers.get('content-type'),'application/pdf');assert.equal(response.headers.get('cache-control'),'no-cache');assert.deepEqual(Buffer.from(await response.arrayBuffer()),next);
 }finally{child.kill();await once(child,'exit').catch(()=>{});await rm(root,{recursive:true,force:true});}
});
