import {defineConfig} from 'vite';
import contact from './api/contact.js';
import assistant from './api/assistant.js';
import {resumeEditor} from './server/resume-editor.js';
export default defineConfig({plugins:[{name:'portfolio-api',configureServer(server){server.middlewares.use((req,res,next)=>{const route=req.url?.split('?')[0];if(route==='/resume-editor')return resumeEditor(req,res);if(route==='/api/contact')return contact(req,res);if(route==='/api/assistant')return assistant(req,res);next();});}}]});
