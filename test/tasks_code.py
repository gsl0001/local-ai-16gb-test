"""Coding tasks in JavaScript. Models' code only ever runs in sandbox.py (no network, no files, no other programs, time limit)."""
R="\n\nReply with one JavaScript code block that contains everything needed. No imports, no require, no eval, no example calls."
C1="""This function should return the free slots in a day, but it has several mistakes.

```js
// busy: list of [start, end] in minutes, in any order, may overlap, touch, or lie partly or fully outside the day.
// Returns the free slots inside [dayStart, dayEnd] that are at least minLength long, in order, as [start, end].
// The list passed in must not be changed.
function freeSlots(busy, dayStart, dayEnd, minLength) {
  const sorted = busy.sort();
  const free = [];
  let cursor = dayStart;
  for (const [start, end] of sorted) {
    if (start - cursor > minLength) {
      free.push([cursor, start]);
    }
    cursor = end;
  }
  if (dayEnd - cursor > minLength) {
    free.push([cursor, dayEnd]);
  }
  return free;
}
```

Fix every mistake, so that it does what the comment says. A slot with no length is never returned, even when minLength is 0. Keep the name and the parameters."""+R
C2="""Write a JavaScript function calc(text) that works out an arithmetic expression given as a string and returns a number.

- Numbers like 3, 0.5 and .5. Spaces are allowed between parts, but not inside a number.
- + - * / with the usual order, and ^ for powers. ^ is done from right to left, so 2^3^2 is 512.
- A minus or plus sign can stand in front of any value, also several in a row. It binds weaker than ^ but stronger than * and /, so -2^2 is -4. It may also follow ^, so 2^-1 is 0.5.
- Parentheses, and the functions min(...) and max(...) with one or more values separated by commas. These names are lower case only.
- Anything that isn't a valid expression throws an Error: empty text, unknown names, missing or extra parts, wrong parentheses. Dividing by zero also throws an Error."""+R
C3="""Write a JavaScript class TtlCache.

- new TtlCache(max, now): max is the largest number of entries (1 or more), now is a function that returns the current time as a number.
- set(key, value, ttl): stores the value. It expires when now() is equal to or later than the time of setting plus ttl. Setting a key that exists replaces its value and ttl and makes it the most recently used; nothing else is removed because of that. If the key is new and the cache is full, first remove all expired entries. If it's still full, remove the least recently used entry.
- get(key): returns the value and makes the entry the most recently used, without changing when it expires. Returns undefined if the key is missing or expired.
- has(key): true or false. It doesn't change the order of use.
- size(): the number of entries that haven't expired.
- keys(): the keys that haven't expired, from least to most recently used.

Keys can be of any type and are compared like in a Map. A stored value can be undefined."""+R
C4="""Write a JavaScript function sheet(cells) for a tiny spreadsheet. cells is an object such as {"A1": 5, "B1": "=A1*2+SUM(A1:A3)", "C1": "hello"}. Return a new object with the same keys and the worked-out values.

- A value is a number, a text, or a formula: a text that starts with "=".
- Formulas have numbers, cell names (one capital letter A-Z and a row from 1 to 99), + - * / with the usual order, parentheses, a minus sign in front of a value, and SUM(X1:Y2) over a rectangle given by two opposite corners in any order. Spaces may appear anywhere between parts.
- A cell that isn't in cells counts as 0. A formula that is only a reference to a text cell, like "=C1", gives that text.
- Using a text in + - * / or with a minus sign gives the error "#VALUE". SUM ignores cells whose value is a text.
- Dividing by zero gives "#DIV".
- Any cell that is part of a loop, or that depends on a cell in a loop, gives "#CYCLE".
- An error in a used cell (also inside SUM) passes on to the formula. If a formula would have more than one error, "#CYCLE" wins, and otherwise the one that comes first when the formula is worked out from left to right.
- All formulas are written correctly. Text cells never start with "#"."""+R
C5="""Write a JavaScript function nextRun(cron, after). cron is a text with five fields separated by spaces: minute (0-59), hour (0-23), day of month (1-31), month (1-12) and day of week (0-7, where both 0 and 7 are Sunday). after is a time like "2026-03-01T10:15:30Z". Everything is in UTC.

Return the first time strictly later than after that matches, with seconds 00, in the form "2026-03-01T10:20:00Z". If there's no match in the ten years after it, return null.

- A field is a list of one or more parts separated by commas. A part is *, a number, a range a-b, */n, or a-b/n. In a-b/n, counting starts at a. In */n, it starts at the lowest value of the field. For the day of week, * means 0-6.
- If both day of month and day of week are something other than exactly *, a day matches when either one matches. Otherwise both must match.
- It must be quick: under a second, also when the answer is years away."""+R
XC1="""Write a JavaScript function parseCsv(text) that returns a list of rows, each a list of texts.

- Fields are separated by commas, rows by \\n or \\r\\n. A line break at the very end doesn't start a new row. Empty text gives [].
- A field may be put in double quotes. Then it can contain commas, line breaks (kept exactly as they are) and double quotes, which are written twice.
- A quote that isn't at the very start of a field is an ordinary character. Spaces are kept.
- An empty line in the middle is a row with one empty field.
- A quoted field that is never closed, or that is followed by anything other than a comma, a line break or the end, throws an Error."""+R
XC2="""This function should return the length of the shortest route between two places, but it has several mistakes.

```js
// roads: list of [from, to, length]. Roads can be used in both directions. Lengths are 0 or more, and may be fractions.
// Returns the length of the shortest route from a to b, 0 if a and b are the same place, and null if there is no route.
function shortest(roads, a, b) {
  const near = {};
  for (const [from, to, length] of roads) {
    near[from] = [[to, length]];
    near[to] = [[from, length]];
  }
  const best = { [a]: 0 };
  const queue = [a];
  const seen = new Set();
  while (queue.length) {
    const place = queue.shift();
    if (place === b) return best[place];
    seen.add(place);
    for (const [next, length] of near[place]) {
      const total = best[place] + length;
      if (!best[next] || total < best[next]) {
        best[next] = total;
        if (!seen.has(next)) queue.push(next);
      }
    }
  }
  return null;
}
```

Fix every mistake, so that it does what the comment says. Place names can be any text, also "constructor". The list passed in must not be changed. Keep the name and the parameters."""+R
XC3="""Write a JavaScript function wrap(text, width) that breaks a text into lines and returns them as a list of texts.

- Words are separated by one or more spaces. No line is longer than width. Put as many words on each line as fit, with one space between them and no spaces at the ends.
- "\\n" in the text always starts a new line. An empty line, or one with only spaces, gives "".
- A word longer than width is cut into pieces of exactly width characters, and the last piece holds the rest. Cutting starts on the current line if there is room for at least one character after a space; that first piece fills the line completely.
- A word may also be broken after a hyphen inside it, and only when the whole word doesn't fit on the current line. Then as many whole hyphen parts as fit go on the current line, and the rest is treated as a new word on the next line. If no hyphen part fits, the word moves to the next line. This also applies to a word longer than width; it is only cut into pieces when the part up to its first hyphen doesn't fit on an empty line.
- width is a whole number of 1 or more."""+R
TASKS={"C1":C1,"C2":C2,"C3":C3,"C4":C4,"C5":C5}
EXTRA={"XC1":XC1,"XC2":XC2,"XC3":XC3}
