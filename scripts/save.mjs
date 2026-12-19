#!/usr/bin/env node
// Save everything to GitHub (the codespace is temporary; the repo is permanent).
//   npm run save                 → commit + push with an automatic message
//   npm run save -- "hdfc script locked"
import { spawnSync } from 'node:child_process';
const msg = process.argv.slice(2).join(' ') || `save ${new Date().toISOString().slice(0, 16).replace('T', ' ')}`;
const git = (...a) => spawnSync('git', a, { stdio: 'inherit' });
git('add', '-A');
const c = spawnSync('git', ['commit', '-m', msg], { stdio: 'inherit' });
if (c.status !== 0) console.log('(nothing new to commit)');
const p = git('push');
console.log(p.status === 0 ? '✓ saved to GitHub' : '✗ push failed — check the Source Control panel');
