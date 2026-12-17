// Inline both artwork sets as data URLs so WebGL can read them from file:// pages.
// The central set preserves the original 16:9 pond; the wide set adds the two mirrored
// 440-pixel bank extensions used by the Windows 3440×1440 wallpaper.
import {readFile,writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
const root=fileURLToPath(new URL('../',import.meta.url));
const python=process.env.PYTHON||(process.platform==='win32'?'python':'python3');
// Windows' indexer / antivirus can hold a just-written file for a moment (open fails with UNKNOWN);
// a short retry keeps the build from failing on that transient share violation.
async function writeStable(file,data){
  for(let attempt=0;;attempt++){
    try{await writeFile(file,data);return;}
    catch(error){if(attempt>=4)throw error;await new Promise(r=>setTimeout(r,150*(attempt+1)));}
  }
}
const run=(script,maxBuffer)=>promisify(execFile)(python,[`${root}scripts/${script}`],{env:{...process.env,PYTHONIOENCODING:'utf-8'},maxBuffer});
const {stdout}=await run('prepare-bed.py',4*1024*1024);
console.log(stdout.trim());
const {stdout:bedJson,stderr:bedLog}=await run('prepare-embed.py',128*1024*1024);
if(bedLog.trim())console.log(bedLog.trim());
const images=JSON.parse(bedJson);
await writeStable(
  `${root}assets/pond-bed.js`,
  `window.POND_IMAGES=${JSON.stringify(images.central)};\n`
  +`window.POND_IMAGE=window.POND_IMAGES.spring;\n`
  +`window.POND_WIDE_IMAGES=${JSON.stringify(images.wide)};\n`
  +`window.POND_WIDE_IMAGE=window.POND_WIDE_IMAGES.spring;\n`
  +`window.POND_SHARED_IMAGES=${JSON.stringify(images.shared)};\n`
  +`window.POND_SHARED_IMAGE=window.POND_SHARED_IMAGES.spring;\n`
);
const lotus=`data:image/png;base64,${(await readFile(`${root}assets/lotus-original.png`)).toString('base64')}`;
const driftImage=`data:image/png;base64,${(await readFile(`${root}assets/drifting-flora.png`)).toString('base64')}`;
const drifters=JSON.parse(await readFile(`${root}assets/drifting-flora.json`,'utf8'));
await writeStable(`${root}assets/pond-data.js`,`window.POND_LOTUS_IMAGE=${JSON.stringify(lotus)};\nwindow.POND_DRIFT_IMAGE=${JSON.stringify(driftImage)};\nwindow.POND_DRIFTERS=${JSON.stringify(drifters)};\n`);
const audio={};
for(const [name,file] of Object.entries({lapping:'pond-water',leaves:'leaves-wind',bird:'garden-bird'}))audio[name]=(await readFile(`${root}assets/audio/${file}.wav`)).toString('base64');
await writeStable(`${root}assets/audio-data.js`,`window.POND_AUDIO=${JSON.stringify(audio)};\n`);
console.log('已生成普通、宽屏与多屏共用内嵌底图 assets/pond-bed.js，以及荷花、漂浮花叶素材 assets/pond-data.js');
console.log('已内嵌自然水声、树叶风声与鸟鸣，离线打开也可播放。');
