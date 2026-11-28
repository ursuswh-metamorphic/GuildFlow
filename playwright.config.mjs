import {defineConfig} from '@playwright/test';
export default defineConfig({testDir:'./tests/design',workers:1,reporter:'list',timeout:30000,
  use:{baseURL:'http://127.0.0.1:4173',browserName:'chromium',channel:process.env.CI?undefined:'chrome'},
  webServer:{command:'node scripts/serve-design.mjs',url:'http://127.0.0.1:4173',reuseExistingServer:!process.env.CI},
  outputDir:'test-results'});
