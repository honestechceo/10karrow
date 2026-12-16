// web/ is the game. This copies it to www/ and adds Capacitor's bridge for the iPhone app.
import { cp, rm, copyFile, readFile, writeFile } from 'node:fs/promises';
await rm('www', { recursive: true, force: true });
await cp('web', 'www', { recursive: true });
await copyFile('node_modules/@capacitor/core/dist/capacitor.js', 'www/capacitor.js');
const html = await readFile('www/index.html', 'utf8');
if (!html.includes('<head>')) throw new Error('web/index.html has no <head>');
await writeFile('www/index.html', html.replace('<head>', '<head><script src="capacitor.js"></script>'));
console.log('www/ is ready');
