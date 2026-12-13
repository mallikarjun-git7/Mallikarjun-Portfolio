import {readFile,writeFile,mkdir,cp} from 'node:fs/promises';
const read=p=>readFile(p,'utf8');await mkdir('dist',{recursive:true});await cp('public','dist',{recursive:true});
const css=await read('src/style.css'),vendor=await read('vendor/react-runtime.js');
const source=(await read('src/main.js')).replace(/^import .*;\s*$/gm,'');const profile=(await read('src/profile.js')).replace(/\bexport const /g,'const ');const faq=(await read('src/faq.js')).replace(/^import .*;\s*$/gm,'').replace('export function','function');
const app=`const {useState,useEffect,useRef}=React;const {createRoot}=ReactDOMClient;\n${profile}\n${faq}\n${source}`;
let html=(await read('index.html')).replace('</head>',()=>`<style>${css}</style></head>`).replace('<script type="module" src="/src/main.js"></script>',()=>`<script>${vendor}</script><script>${app}</script>`);await writeFile('dist/index.html',html);console.log('Offline React bundle built: dist/index.html');
