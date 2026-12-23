// Draws the page: two panels and the one slider that drives both.
"use strict";
(function () {
  const REGIONS = ["edmonton", "calgary"];
  const MAP = { width: 480, height: 440, pad: 6 };
  const CHART = { width: 480, height: 230, left: 50, right: 24, top: 14, bottom: 46 };
  const STEP_MS = 700;
  // Central meridian of 10-TM (Forest), the projection the boundaries were built in.
  const projection = () => d3.geoTransverseMercator().rotate([115, 0]);

  const load = (name) => fetch(`data/${name}.json`, { cache: "no-cache" }).then((r) => {
    if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`);
    return r.json();
  });

  const yearLines = (features) => ({
    type: "FeatureCollection", features: features.filter((f) => f.properties.basis === "year_line"),
  });

  function legendItem(list, classes, text) {
    const li = list.append("li");
    li.append("span").attr("class", `swatch ${classes}`);
    li.append("span").text(text);
  }

  function buildMap(section, region, panels, features, scale) {
    const members = new Map(panels.regions[region].members.map((m) => [m.muni_id, m]));
    const core = panels.regions[region].members[0];
    const legend = section.append("ul").attr("class", "legend");
    const svg = section.append("svg").attr("class", "map")
      .attr("viewBox", `0 0 ${MAP.width} ${MAP.height}`)
      .attr("role", "group").attr("aria-label", `Map of ${core.name} and its ring`);
    const named = section.append("p").attr("class", "named");

    const p = projection().scale(scale).translate([0, 0]);
    const [[x0, y0], [x1, y1]] = d3.geoPath(p).bounds(yearLines(features));
    p.translate([(MAP.width - x0 - x1) / 2, (MAP.height - y0 - y1) / 2]);
    const path = d3.geoPath(p);
    const empty = svg.append("text").attr("class", "empty").attr("x", MAP.width / 2).attr("y", MAP.height / 2);
    const layer = svg.append("g");
    const hint = "Point at, tap or tab to a municipality to name it.";

    return function draw(stop) {
      const before = stop === model.BEFORE;
      // The later outline goes underneath, so what it added shows around the earlier one.
      const shown = model.featuresAt(features, stop)
        .sort((a, b) => before ? b.properties.valid_from - a.properties.valid_from : 0);
      const earliest = d3.min(shown, (f) => f.properties.valid_from);
      const label = ({ properties: q }) => before
        ? `${members.get(q.member_id).name}, ${q.valid_from}`
        : `${members.get(q.member_id).name} (${q.side})`;
      layer.selectAll("path")
        .data(shown, (f) => before ? `snapshot-${f.properties.valid_from}` : f.properties.member_id)
        .join("path")
        .attr("class", (f) => before && f.properties.valid_from !== earliest ? "core later" : f.properties.side)
        .attr("d", path)
        .attr("tabindex", 0).attr("role", "img").attr("aria-label", label)
        .on("pointerenter focus click", (_, f) => named.text(label(f)))
        .on("pointerleave blur", () => named.text(hint))
        .order();
      empty.text(shown.length ? "" : `No boundary here before ${panels.first_year}`);
      named.text(shown.length ? hint : "");

      legend.selectAll("*").remove();
      if (!before) {
        legendItem(legend, "core", `Core: ${core.name}`);
        legendItem(legend, "ring", `Ring: ${members.size - 1} other municipalities`);
      } else {
        for (const f of [...shown].reverse()) {
          const y = f.properties.valid_from;
          legendItem(legend, y === earliest ? "core" : "core later",
            y === earliest ? `${core.name}, ${y}` : `Added by ${y}`);
        }
      }
    };
  }

  function buildChart(section, region, panels, yDomain, setStop) {
    const rows = panels.regions[region].nr;
    const { width, height, left, right, top, bottom } = CHART;
    const stops = model.stops(panels);
    const x = d3.scalePoint(stops, [left + 12, width - right]);
    const y = d3.scaleLinear(yDomain, [height - bottom, top]);
    const base = height - bottom;

    section.append("p").attr("class", "chart-title")
      .text(`Core’s share of the region’s non-residential assessment (axis starts at ${d3.format(".0%")(yDomain[0])})`);
    // The slider is the keyboard's way to every value, and the table below holds them all.
    const svg = section.append("svg").attr("class", "chart").attr("viewBox", `0 0 ${width} ${height}`)
      .attr("role", "img").attr("aria-label", "Line chart of the share by year. The table below has every value.");
    svg.append("rect").attr("width", width).attr("height", height).attr("fill", "transparent");
    for (const t of y.ticks(5)) {
      svg.append("line").attr("class", "grid").attr("x1", left).attr("x2", width - right).attr("y1", y(t)).attr("y2", y(t));
      svg.append("text").attr("x", left - 6).attr("y", y(t)).attr("dy", ".35em").attr("text-anchor", "end").text(d3.format(".0%")(t));
    }
    for (const t of stops.filter((s) => s !== model.BEFORE && s % 5 === 0)) {
      svg.append("text").attr("x", x(t)).attr("y", base + 26).attr("text-anchor", "middle").text(t);
    }
    svg.append("text").attr("x", left - 12).attr("y", base + 26).text("Before");
    svg.append("text").attr("x", left - 12).attr("y", base + 42).text("▲ year with events, listed below when selected");

    // Marks, not buttons: a year is too narrow to tap.
    const eventStops = [...new Set(panels.regions[region].events.map((e) => model.eventStop(panels, e)))];
    const ticks = svg.append("g").selectAll("path").data(eventStops).join("path")
      .attr("d", d3.symbol(d3.symbolTriangle, 36)).attr("transform", (s) => `translate(${x(s)},${base + 8})`);

    const at = (r) => [x(r.taxation_year), y(r.core_share)];
    svg.append("path").attr("class", "line").attr("d", d3.line()(rows.filter((r) => !r.capped).map(at)));
    svg.append("g").selectAll("circle").data(rows.filter((r) => r.capped)).join("circle")
      .attr("class", "capped").attr("r", 4).attr("cx", (r) => at(r)[0]).attr("cy", (r) => at(r)[1]);

    const playhead = svg.append("line").attr("class", "playhead").attr("y1", top).attr("y2", base);
    const now = svg.append("circle").attr("class", "now").attr("r", 5);
    const hover = svg.append("g").attr("class", "hover").attr("display", "none");
    hover.append("line").attr("y1", top).attr("y2", base);
    hover.append("text").attr("y", base - 6);

    const nearest = (event) => {
      const px = d3.pointer(event, svg.node())[0];
      return d3.least(stops, (s) => Math.abs(x(s) - px));
    };
    svg.on("click", (event) => setStop(nearest(event)))
      .on("pointermove", (event) => {
        if (event.pointerType !== "mouse") return;
        const s = nearest(event), r = model.rowAt(panels, region, s);
        const flip = x(s) > width / 2;
        hover.attr("display", null).attr("transform", `translate(${x(s)},0)`);
        hover.select("text").attr("x", flip ? -6 : 6).attr("text-anchor", flip ? "end" : "start")
          .text(r ? `${s}: ${model.percent(r.core_share)}${r.capped ? " (capped)" : ""}` : model.stopName(panels, s));
      })
      .on("pointerleave", () => hover.attr("display", "none"));

    return function draw(stop) {
      const r = model.rowAt(panels, region, stop);
      playhead.attr("x1", x(stop)).attr("x2", x(stop));
      now.attr("display", r ? null : "none");
      if (r) now.attr("cx", at(r)[0]).attr("cy", at(r)[1]);
      ticks.attr("class", (s) => s === stop ? "tick on" : "tick");
    };
  }

  function buildReading(section, region, panels) {
    const p = section.append("p").attr("class", "reading");
    const core = panels.regions[region].members[0];
    return function draw(stop) {
      const r = model.rowAt(panels, region, stop);
      p.text("");
      if (!r) {
        p.text(`The assessment series starts at ${panels.first_year}, so there is no share to show here.`);
        return;
      }
      p.append("strong").text(model.percent(r.core_share));
      p.append("span").text(` of the region’s non-residential assessment was in the ${core.name} in ${stop}: `
        + `${model.billions(r.core_value)}, against ${model.billions(r.ring_value)} in the ring.`
        + (r.capped ? " A capped year: see the note on hollow points." : ""));
    };
  }

  function buildEvents(section, region, panels) {
    const box = section.append("div").attr("class", "events");
    const heading = box.append("h3"), list = box.append("ul");
    return function draw(stop) {
      const events = model.eventsAt(panels, region, stop);
      const name = model.stopName(panels, stop).replace("Before", "before");
      heading.text(events.length ? `Events, ${name}` : `No events listed for ${name}`);
      list.selectAll("li").remove();
      for (const e of events) {
        const li = list.append("li");
        li.append("span").text(`${model.eventDate(e)}: ${e.title}.`);
        li.append("span").attr("class", "source").text(`Source: ${e.source}`);
      }
    };
  }

  function buildLists(section, region, panels) {
    const { members, nr } = panels.regions[region];
    const text = section.append("p").attr("class", "members");
    text.append("strong").text("Ring: ");
    text.append("span").text(`${members.slice(1).map((m) => m.name).join(", ")}.`);

    const details = section.append("details");
    details.append("summary").text("Every year as a table");
    const table = details.append("div").attr("class", "table").append("table");
    table.append("thead").append("tr").selectAll("th")
      .data(["Year", "Core share", "Core", "Ring", "Basis"]).join("th").attr("scope", "col").text((d) => d);
    table.append("tbody").selectAll("tr").data(nr).join("tr").selectAll("td")
      .data((r) => [r.taxation_year, model.percent(r.core_share), model.billions(r.core_value),
        model.billions(r.ring_value), r.basis_note]).join("td").text((d) => d);
  }

  function start(panels, boundaries) {
    const stops = model.stops(panels);
    const figures = model.figures(panels);
    for (const span of document.querySelectorAll("[data-fig]")) span.textContent = figures[span.dataset.fig];

    // One map scale and one share axis for both panels, so they compare by eye.
    const box = [[MAP.pad, MAP.pad], [MAP.width - MAP.pad, MAP.height - MAP.pad]];
    const scale = d3.min(boundaries, (b) => projection().fitExtent(box, yearLines(b.features)).scale());
    const lowest = d3.min(REGIONS, (r) => d3.min(panels.regions[r].nr, (row) => row.core_share));
    const yDomain = [Math.floor(lowest * 10) / 10, 1];

    const slider = document.getElementById("year");
    const yearName = document.getElementById("year-name");
    const play = document.getElementById("play");
    const draws = [];
    let timer = null;

    function show(stop) {
      const name = model.stopName(panels, stop);
      slider.value = stops.indexOf(stop);
      slider.setAttribute("aria-valuetext", name);
      yearName.textContent = name;
      for (const draw of draws) draw(stop);
    }
    function pause() {
      clearInterval(timer);
      timer = null;
      play.textContent = "Play";
    }
    function setStop(stop) {
      pause();
      show(stop);
    }

    REGIONS.forEach((region, i) => {
      const section = d3.select(document.getElementById(region));
      draws.push(buildMap(section, region, panels, boundaries[i].features, scale));
      draws.push(buildReading(section, region, panels));
      draws.push(buildChart(section, region, panels, yDomain, setStop));
      draws.push(buildEvents(section, region, panels));
      buildLists(section, region, panels);
    });

    slider.max = stops.length - 1;
    slider.addEventListener("input", () => setStop(stops[Number(slider.value)]));
    play.addEventListener("click", () => {
      if (timer) return pause();
      const from = stops[Number(slider.value)];
      if (from === model.BEFORE || from === panels.last_year) show(panels.first_year);
      play.textContent = "Pause";
      timer = setInterval(() => {
        const next = stops[Number(slider.value) + 1];
        show(next);
        if (next === panels.last_year) pause();
      }, STEP_MS);
    });

    show(panels.last_year);
    document.getElementById("status").hidden = true;
    document.getElementById("app").hidden = false;
  }

  Promise.all([load("panels"), ...REGIONS.map((r) => load(`boundaries_${r}`))])
    .then(([panels, ...boundaries]) => start(panels, boundaries))
    .catch((error) => {
      document.getElementById("status").textContent = `The page could not load its data (${error.message}).`;
      throw error;
    });
})();
