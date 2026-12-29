// Copyright (c) 2026 Freedo Tech. All rights reserved.

const repository = 'bird-mini-dev-ontology-validation';
const owner = 'allo-okay';

/** @type {import('@docusaurus/types').Config} */
module.exports = {
  title: 'BIRD Mini-Dev',
  tagline: 'Ontology retrieval and SQL execution on 500 PostgreSQL questions',
  url: 'https://allo-okay.github.io',
  baseUrl: '/bird-mini-dev-ontology-validation/',
  organizationName: owner,
  projectName: repository,
  onBrokenLinks: 'throw',
  presets: [['classic', {
    docs: {editUrl: `https://github.com/${owner}/${repository}/edit/main/site/`},
    blog: false,
    theme: {customCss: require.resolve('./src/site.css')},
  }]],
  themeConfig: {
    colorMode: {defaultMode: 'light', disableSwitch: false, respectPrefersColorScheme: false},
    navbar: {
      title: 'BIRD Mini-Dev',
      items: [
        {to: '/', exact: true, label: 'Results', position: 'left'},
        {to: '/docs/method/', label: 'Method', position: 'left'},
        {to: '/docs/reproduce/', label: 'Reproduce', position: 'left'},
        {href: `https://github.com/${owner}/${repository}`, label: 'GitHub', position: 'right'},
      ],
    },
    footer: {
      copyright: 'BIRD Mini-Dev benchmark · Freedo Tech',
    },
  },
};
