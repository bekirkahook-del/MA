/* Free local voice (Kokoro, Apache-2.0). First run downloads the 326 MB model; after that it works offline.
   Every line is saved in .cache, so changing one line only re-records that line. */
import fs from "fs";import path from "path";import crypto from "crypto";import {fileURLToPath} from "url";
const DIR=path.join(path.dirname(fileURLToPath(import.meta.url)),".cache");export const SR=24000;
export const VOICE={Jake:"am_fenrir",Bella:"af_heart"}; /* closest match to the hosts in the ib / pe / pm videos */
let tts=null;const load=async()=>tts||(tts=await (await import("kokoro-js")).KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX",{dtype:"fp32",device:"cpu"}));
const trim=a=>{const T=.012,N=240;let s=0,e=a.length;const loud=i=>{let m=0;for(let k=i;k<Math.min(a.length,i+N);k++)m=Math.max(m,Math.abs(a[k]));return m>T};while(s<e&&!loud(s))s+=N;while(e>s+N&&!loud(e-N))e-=N;return a.slice(Math.max(0,s-960),Math.min(a.length,e+1440))};
export async function speak(text,host){fs.mkdirSync(DIR,{recursive:true});const v=VOICE[host],f=path.join(DIR,crypto.createHash("sha1").update(v+"|1|"+text).digest("hex")+".f32");
  if(fs.existsSync(f)){const b=fs.readFileSync(f);return new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))}
  const r=await (await load()).generate(text,{voice:v,speed:1});const a=trim(r.audio);fs.writeFileSync(f,Buffer.from(a.buffer,a.byteOffset,a.byteLength));return a}
