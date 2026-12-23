// What each slider stop shows, worked out from the loaded data. No DOM, so
// tests/test_page_model.py can run it in Node.
"use strict";
(function (root) {
  const BEFORE = "before";
  const MINUS = "−";
  const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December"];

  // The slider's stops: "Before 1997", then every year.
  function stops(panels) {
    const out = [BEFORE];
    for (let y = panels.first_year; y <= panels.last_year; y++) out.push(y);
    return out;
  }

  function stopName(panels, stop) {
    return stop === BEFORE ? `Before ${panels.first_year}` : String(stop);
  }

  // One polygon per member in a year; the core-only snapshots before the first year.
  function featuresAt(features, stop) {
    return features.filter(({ properties: p }) => stop === BEFORE
      ? p.basis === "snapshot"
      : p.basis === "year_line" && p.valid_from <= stop && stop <= p.valid_to);
  }

  function eventStop(panels, event) {
    const year = Number(event.date.slice(0, 4));
    return year < panels.first_year ? BEFORE : year;
  }

  function eventsAt(panels, region, stop) {
    return panels.regions[region].events.filter((e) => eventStop(panels, e) === stop);
  }

  // The date at the precision its source gives.
  function eventDate(event) {
    const [y, m, d] = event.date.split("-");
    if (event.precision === "year") return y;
    const month = MONTHS[Number(m) - 1];
    return event.precision === "month" ? `${month} ${y}` : `${month} ${Number(d)}, ${y}`;
  }

  function rowAt(panels, region, stop) {
    return panels.regions[region].nr.find((r) => r.taxation_year === stop) || null;
  }

  const percent = (x) => `${(x * 100).toFixed(1)}%`;
  const points = (x) => (x * 100).toFixed(1);
  const billions = (x) => `$${(x / 1e9).toFixed(1)} billion`;
  const change = (x) => `${x < 0 ? MINUS : "+"}${Math.abs(x * 100).toFixed(0)}%`;

  // The numbers in the page's text, by the data-fig name that holds each one.
  function figures(panels) {
    const { edmonton, calgary } = panels.regions;
    const [from, to] = panels.caveat_years;
    return {
      "first-year": String(panels.first_year),
      "last-capped-year": String(panels.headline_start - 1),
      "headline-start": String(panels.headline_start),
      "last-year": String(panels.last_year),
      "caveat-from": String(from),
      "caveat-to": String(to),
      "edmonton-core-change": change(edmonton.caveat.core_change),
      "calgary-core-change": change(calgary.caveat.core_change),
      "cma-lift-min": points(calgary.cma.lift_min),
      "cma-lift-max": points(calgary.cma.lift_max),
      "cma-fall": points(calgary.cma.fall_cma),
      "board-fall": points(calgary.cma.fall_board),
    };
  }

  const model = { BEFORE, stops, stopName, featuresAt, eventStop, eventsAt, eventDate,
    rowAt, percent, billions, figures };
  if (typeof module !== "undefined" && module.exports) module.exports = model;
  else root.model = model;
})(this);
