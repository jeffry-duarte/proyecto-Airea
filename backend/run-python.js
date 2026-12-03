import { spawn } from 'node:child_process';
import path from 'node:path';

const [script, ...scriptArgs] = process.argv.slice(2);
if (!script) {
  console.error('Specify a Python script to run.');
  process.exit(2);
}

const virtualEnvPython = process.env.VIRTUAL_ENV
  ? path.join(
    process.env.VIRTUAL_ENV,
    process.platform === 'win32' ? 'Scripts' : 'bin',
    process.platform === 'win32' ? 'python.exe' : 'python3'
  )
  : null;
const executable = process.env.PYTHON
  || virtualEnvPython
  || (process.platform === 'win32' ? 'py' : 'python3');
const interpreterArgs = process.platform === 'win32' && !process.env.PYTHON && !virtualEnvPython
  ? ['-3']
  : [];
const python = spawn(executable, [...interpreterArgs, script, ...scriptArgs], {
  stdio: 'inherit',
  env: process.env
});

python.on('error', (error) => {
  console.error(`Could not start Python (${executable}):`, error.message);
  process.exitCode = 1;
});
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => {
    if (python.exitCode === null && !python.killed) python.kill(signal);
  });
}
python.on('exit', (code, signal) => {
  process.exitCode = signal === 'SIGINT' ? 0 : signal ? 1 : (code ?? 1);
});
