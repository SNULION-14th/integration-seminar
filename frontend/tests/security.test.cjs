const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {JSDOM} = require('jsdom');
const source = readFileSync(require('node:path').join(__dirname, '../main.js'), 'utf8');

function setup() {
  const dom = new JSDOM('<div id="result"></div><input id="query">', {
    url: 'http://localhost:3000/', runScripts: 'outside-only'
  });
  dom.window.eval(source);
  return dom.window;
}

test('stored XSS and malformed image paths remain inert text', () => {
  const window = setup();
  const payload = '<img src=x onerror="alert(1)">';
  window.renderResults([{title: payload, description: '<svg onload=alert(2)>',
    image_path: 'uploads/a.png" onerror="alert(3)', created_at: '<img src=x onerror=alert(4)>'}]);
  assert.equal(window.document.querySelector('h4').textContent, payload);
  assert.equal(window.document.querySelectorAll('img, svg, [onerror], script').length, 0);
  window.renderResults([{title: 'valid', image_path: 'uploads/abc.png'}]);
  assert.equal(window.document.querySelector('img').src, 'http://localhost:8000/uploads/abc.png');
  for (const image_path of ['javascript:alert(1)', '//evil.test/x.png', 'uploads/../bad.png', 'uploads/a.svg']) {
    window.renderResults([{title: 'blocked', image_path}]);
    assert.equal(window.document.querySelectorAll('img').length, 0);
  }
});

test('search encodes input, and fetch errors are rendered as text', async () => {
  const window = setup();
  const payload = '<img src=x onerror="alert(1)">';
  window.document.getElementById('query').value = payload;
  window.fetch = async (url) => {
    assert.equal(new URL(url).searchParams.get('query'), payload);
    throw new Error(payload);
  };
  await window.searchItems();
  assert.equal(window.document.querySelectorAll('img').length, 0);
  assert.ok(window.document.getElementById('result').textContent.includes(payload));
});

test('all-items calls MySQL endpoint, renders rows, then handles empty results', async () => {
  const window = setup();
  window.fetch = async url => {
    assert.equal(url, 'http://localhost:8000/items/');
    return {ok: true, json: async () => [{title: 'newest'}, {title: 'oldest'}]};
  };
  await window.getAllItems();
  assert.deepEqual(Array.from(window.document.querySelectorAll('h4'), el => el.textContent), ['newest', 'oldest']);
  window.fetch = async () => ({ok: true, json: async () => []});
  await window.getAllItems();
  assert.equal(window.document.getElementById('result').textContent, '결과가 없습니다.');
});
