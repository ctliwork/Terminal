// Before compiling: picks the version (0.1.<run number>), tags the commit
// being released (never moving an existing tag), and writes the version into
// tauri.conf.json so the installer and the updater manifest carry it.
import fs from 'node:fs';
import { randomUUID } from 'node:crypto';

const repo = process.env.GITHUB_REPOSITORY;
const sha = process.env.GITHUB_SHA;
if (!/^[0-9a-f]{40}$/.test(sha || '')) throw new Error('Missing source SHA.');
const version = `0.1.${process.env.GITHUB_RUN_NUMBER}`;
const tag = `v${version}`;
const headers = {
  Authorization: `Bearer ${process.env.GH_TOKEN}`,
  Accept: 'application/vnd.github+json',
  'X-GitHub-Api-Version': '2022-11-28',
};
const url = (route) => `https://api.github.com/repos/${repo}/${route}`;

const existing = await fetch(url(`git/ref/tags/${tag}`), { headers });
if (existing.status === 404) {
  const res = await fetch(url('git/refs'), {
    method: 'POST',
    headers: { ...headers, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ref: `refs/tags/${tag}`, sha }),
  });
  if (!res.ok) throw new Error(`Cannot create tag ${tag}: HTTP ${res.status}: ${await res.text()}`);
} else {
  if (!existing.ok) throw new Error(`Cannot check tag ${tag}: HTTP ${existing.status}`);
  if ((await existing.json()).object?.sha !== sha) throw new Error(`Tag ${tag} already points at another commit.`);
}

const confPath = 'src-tauri/tauri.conf.json';
const conf = JSON.parse(fs.readFileSync(confPath, 'utf8'));
conf.version = version;
fs.writeFileSync(confPath, JSON.stringify(conf, null, 2) + '\n');

const notes = (process.env.RELEASE_NOTES || '').trim() || '下載 Terminal_x64-setup.exe 安裝。已安裝的版本會自動提示更新。';
const delimiter = `NOTES_${randomUUID()}`;
fs.appendFileSync(process.env.GITHUB_OUTPUT, `version=${version}\ntag=${tag}\nnotes<<${delimiter}\n${notes}\n${delimiter}\n`);
fs.appendFileSync(process.env.GITHUB_ENV, `VERSION=${version}\nTAG=${tag}\n`);
console.log(`Prepared ${tag} at ${sha}.`);
