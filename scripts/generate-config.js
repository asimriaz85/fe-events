import { writeFileSync } from 'fs';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));

const config = {
  API_URL: process.env.API_URL || '/api',
};

const configContent = `window.APP_CONFIG = ${JSON.stringify(config, null, 2)};
`;

const outputPath = join(__dirname, '../dist/config.js');
writeFileSync(outputPath, configContent);

console.log('Generated config.js with API_URL:', config.API_URL);
