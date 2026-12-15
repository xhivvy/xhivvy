import pk from '../data/packages.json';

export const pkgCount = pk.packages.length;
const pipName = (p) => p.name;
export const requirementsTxt =
  `# Tested on Python ${pk.python} (${pk.testedOn}). Install with: pip install -r requirements.txt\n` +
  pk.packages.map(p => `${pipName(p)}==${p.version}`).join('\n') + '\n';
export const environmentYml =
  `name: tidal-decay\nchannels:\n  - conda-forge\ndependencies:\n  - python=${pk.python}\n  - pip\n  - pip:\n` +
  pk.packages.map(p => `      - ${pipName(p)}==${p.version}`).join('\n') + '\n';
export const venvCmds = `python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install --upgrade pip
pip install -r requirements.txt
python -c "import astropy, batman, emcee, photutils; print('environment OK')"`;
export const condaCmds = `conda env create -f environment.yml
conda activate tidal-decay
python -c "import astropy, batman, emcee, photutils; print('environment OK')"`;
