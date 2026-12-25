// 한 사람에게만 줄 것을 잠근다: node gift.mjs <폴더> <나갈 파일> [열쇠]
// 열쇠가 짧으면(숫자 네 자리 따위) 긴열쇠+짧은열쇠로 잠그고, 긴 쪽은 주소에 #gift-긴열쇠로 붙여 준다. 짧은 것만으로 잠그면 금방 뚫린다
// 폴더에는 gift.html(끼워 넣을 조각)과 거기서 쓰는 그림과 글꼴, 있으면 song.mp3. 공개 저장소에는 잠근 파일만 올리고, 폴더와 열쇠는 올리지 않는다
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
const [, , dir, out, given] = process.argv, sub = crypto.subtle, abc = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
const code = given || [...crypto.getRandomValues(new Uint8Array(64))].filter(b => b < 248).slice(0, 16).map(b => abc[b % 31]).join('').replace(/(.{4})(?=.)/g, '$1-');
const TYPE = { png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', mp3: 'audio/mpeg', woff2: 'font/woff2' };
const names = readdirSync(dir).filter(n => TYPE[n.split('.').pop()]), data = names.map(n => readFileSync(`${dir}/${n}`));
const head = Buffer.from(JSON.stringify({ html: readFileSync(`${dir}/gift.html`, 'utf8'), files: names.map((n, i) => ({ name: n, type: TYPE[n.split('.').pop()], size: data[i].length })) }));
const size = Buffer.alloc(4); size.writeUInt32BE(head.length);
const salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
const base = await sub.importKey('raw', new TextEncoder().encode(code.toUpperCase().replace(/[^A-Z0-9]/g, '')), 'PBKDF2', false, ['deriveKey']);
const aes = await sub.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: 600000 }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt']);
writeFileSync(out, Buffer.concat([salt, iv, Buffer.from(await sub.encrypt({ name: 'AES-GCM', iv }, aes, Buffer.concat([size, head, ...data])))]));
console.log(code);
