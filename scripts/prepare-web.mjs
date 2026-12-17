// web/ is the game. This copies it to www/ and adds Capacitor's bridge and live updates and video ads for the iPhone app.
import { cp, rm, copyFile, readFile, writeFile } from 'node:fs/promises';
await rm('www', { recursive: true, force: true });
await cp('web', 'www', { recursive: true });
await copyFile('node_modules/@capacitor/core/dist/capacitor.js', 'www/capacitor.js');
await copyFile('app/live.js', 'www/live.js');
await copyFile('app/ads.js', 'www/ads.js');
const html = await readFile('www/index.html', 'utf8');
if (!html.includes('<head>') || !html.includes('</body>')) throw new Error('web/index.html needs <head> and </body>');
await writeFile('www/index.html', html.replace('<head>', '<head><script src="capacitor.js"></script>').replace('</body>', '<script src="live.js"></script><script src="ads.js"></script></body>'));
console.log('www/ is ready');
