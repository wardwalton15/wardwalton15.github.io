const byId = id => document.getElementById(id);
const colors = ['#d6d5c8', '#9ec7ba', '#5c9f97', '#297975', '#105459', '#092f38'];
const shade = n => colors[[1, 2, 5, 10, 25].filter(min => n >= min).length];
const quantity = n => n + (n === 1 ? ' book' : ' books');
const normalize = s => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();

async function buildAtlas() {
  const [books, svg] = await Promise.all(['data/books.json', 'data/world.svg'].map(async url => {
    const version = document.currentScript.dataset.version;
    const response = await fetch(url + "?v=" + version);
    if (!response.ok) throw Error(url);
    return url.endsWith('json') ? response.json() : response.text();
  }));
  const countries = new Map();
  for (const [, , country] of books) {
    if (country) countries.set(country, (countries.get(country) || 0) + 1);
  }
  const select = byId('country');
  const search = byId('search');
  const list = byId('books');
  const more = byId('more');
  byId('totals').textContent = quantity(books.length) + ' · ' + countries.size + ' countries';
  select.add(new Option('All countries', '*'));
  for (const country of [...countries.keys()].sort()) {
    select.add(new Option(country + ' (' + countries.get(country) + ')', country));
  }
  if (books.some(row => !row[2])) select.add(new Option('Unmapped', ''));

  byId('chart').append(new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement);
  const shapes = document.querySelectorAll('#chart [data-country]');
  const label = byId('hover');
  function describe(country) {
    label.textContent = countries.has(country)
      ? country + ' · ' + quantity(countries.get(country)) : 'Books by author country';
  }
  for (const shape of shapes) {
    const country = shape.dataset.country;
    const n = countries.get(country) || 0;
    shape.setAttribute('fill', shade(n));
    shape.onpointerenter = () => label.textContent = country + ' · ' + quantity(n);
    shape.onpointerleave = () => describe(select.value);
    if (n) {
      shape.classList.add('read');
      shape.onclick = () => {
        select.value = select.value === country ? '*' : country;
        search.value = '';
        render();
      };
    }
  }
  ['0', '1', '2–4', '5–9', '10–24', '25+'].forEach((range, i) => {
    const item = document.createElement('span');
    item.style.setProperty('--swatch', colors[i]);
    item.textContent = range;
    byId('legend').append(item);
  });

  let limit;
  function render(expand = false) {
    limit = expand ? limit + 12 : 12;
    const query = normalize(search.value.trim());
    const matches = books.filter(([title, author, country]) =>
      (select.value === '*' || country === select.value) &&
      normalize(title + ' ' + author).includes(query));
    for (const shape of shapes) shape.classList.toggle('selected', shape.dataset.country === select.value);
    describe(select.value);
    byId('count').textContent = quantity(matches.length);
    list.replaceChildren();
    for (const [title, author, country] of matches.slice(0, limit)) {
      const row = document.createElement('li');
      const details = document.createElement('small');
      details.textContent = author + ' · ' + (country || 'Unmapped');
      row.append(title, details);
      list.append(row);
    }
    if (!matches.length) list.textContent = 'No matches. Try another title, author or country.';
    more.hidden = matches.length <= limit;
  }
  more.onclick = () => render(true);
  select.onchange = search.oninput = () => render();
  render();
}
buildAtlas().catch(error => {
  byId('totals').textContent = 'Couldn’t load the map. Please reload the page.';
  console.error(error);
});
