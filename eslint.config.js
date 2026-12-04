'use strict';
const js = require('@eslint/js');
const globals = require('globals');
module.exports = [
  { ignores: ['node_modules/', '.dev-team/', '.claude/'] },
  js.configs.recommended,
  { rules: { 'no-unused-vars': ['error', { caughtErrors: 'none' }] } },
  { files: ['app/**/*.js'], languageOptions: { sourceType: 'script', globals: { ...globals.browser, module: 'writable' } } },
  { files: ['tests/**/*.js', 'eslint.config.js'], languageOptions: { sourceType: 'commonjs', globals: { ...globals.node } } }
];
