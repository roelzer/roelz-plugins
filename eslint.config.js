'use strict';
const js = require('@eslint/js');
const globals = require('globals');
module.exports = [
  { ignores: ['node_modules/', '.dev-team/', '.claude/'] },
  js.configs.recommended,
  { rules: { 'no-unused-vars': ['error', { caughtErrors: 'none' }] } },
  { files: ['app/**/*.js'], languageOptions: { sourceType: 'script', globals: { ...globals.browser, module: 'writable' } } },
  { files: ['tests/**/*.js', 'eslint.config.js'], languageOptions: { sourceType: 'commonjs', globals: { ...globals.node } } },
  // Ende-zu-Ende-Tests führen Code im Browser aus (page.evaluate) und prüfen absichtlich Sonderzeichen.
  { files: ['tests/**/*.js'], languageOptions: { globals: { ...globals.browser } }, linterOptions: { reportUnusedDisableDirectives: 'off' }, rules: { 'no-irregular-whitespace': 'off' } }
];
