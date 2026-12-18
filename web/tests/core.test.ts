import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { computeErlangC } from '../src/lib/erlang.ts';
import { clampDpr, enuToLatLon, latLonToEnu } from '../src/lib/geo.ts';
import {
  AREA_ANCHOR_STRIDE,
  computePackedAreaGeo,
  projectGeoJsonToEnuF32,
  unpackAreaAnchors,
} from '../src/lib/geoWorkerMath.ts';
import { TwinThreeScene } from '../src/scene/mapSceneBuilder.ts';
import { DesignSchema, RealAreasSchema, ResultsSchema, TimeseriesSchema } from '../src/data/schemas.ts';
import { METRICS } from '../src/data/metrics.ts';
import {
  extractSimIncidents,
  findActiveIncidentAtHour,
  findFirstIncidentHour,
  resolveAssetCoords,
} from '../src/lib/incidents.ts';
import type { LoadedDataset } from '../src/data/types.ts';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webRoot = path.resolve(__dirname, '..');
const repoRoot = path.resolve(webRoot, '..');

test('computeErlangC handles stable and unstable regimes accurately', () => {
  const res = computeErlangC(3.5 / 8760, 1 / 6, 2);
  assert.equal(res.stable, true);
  assert.ok(res.rho > 0 && res.rho < 0.01);
  assert.ok(res.erlangC > 0 && res.erlangC < 0.001);
  assert.ok(res.wqHours >= 0);

  const unstable = computeErlangC(1.0, 0.25, 2);
  assert.equal(unstable.stable, false);
  assert.equal(unstable.erlangC, 1);
  assert.equal(unstable.wqHours, Number.POSITIVE_INFINITY);
});

test('latLonToEnu and enuToLatLon round-trip within sub-millimeter precision', () => {
  const origin = { lat: 27.26058, lon: 31.29488 };
  const target = { lat: 27.2157, lon: 31.1674 };
  const enu = latLonToEnu(target.lat, target.lon, origin);
  const back = enuToLatLon(enu.x, enu.z, origin);
  assert.ok(Math.abs(back.lat - target.lat) < 1e-9);
  assert.ok(Math.abs(back.lon - target.lon) < 1e-9);
});

test('real design, results, and timeseries JSON pass Zod schemas and version match', () => {
  const design = DesignSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'design', 'design_v27-final.json'), 'utf-8')),
  );
  const results = ResultsSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'results.json'), 'utf-8')),
  );
  const ts = TimeseriesSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'timeseries.json'), 'utf-8')),
  );
  const areas = RealAreasSchema.parse(
    JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'real_areas.json'), 'utf-8')),
  );

  assert.equal(design.params.version, 'v27');
  assert.equal(results.design_version, design.params.version);
  assert.equal(ts.meta.design_version, design.params.version);
  assert.equal(ts.hourly.t.length, ts.meta.hours);

  const mockDataset = {
    design,
    results,
    derived: {} as LoadedDataset['derived'],
    areas,
    basemapBounds: null,
    basemap2026Bounds: null,
    basemapAvailable: false,
    basemap2026Available: false,
    timeseries: ts,
    mtimes: {},
  } satisfies LoadedDataset;

  assert.equal(METRICS.storage_installed.compute(mockDataset), 15750);
  assert.equal(METRICS.storage_in_balance.compute(mockDataset), 14000);
  assert.equal(METRICS.subzone_total.compute(mockDataset), 36);
  const dmaRank = METRICS.dma_rank.compute(mockDataset);
  assert.equal(dmaRank.length, 11);
  assert.ok(dmaRank[0].id.startsWith('FEED-'), `Expected FEED-* feeder id, got ${dmaRank[0].id}`);
});

test('real_areas.json validates cleanly with 63 non-DMA official areas', () => {
  const areas = RealAreasSchema.parse(
    JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'real_areas.json'), 'utf-8')),
  );
  assert.equal(areas.length, 63);
  const traced = areas.filter((a) => a.boundary_status === 'pdf_traced');
  const points = areas.filter((a) => a.boundary_status === 'no_published_boundary');
  assert.equal(traced.length, 53);
  assert.equal(points.length, 10);
  for (const area of areas) {
    assert.ok(area.hayy.trim().length > 0, `Area ${area.id} missing hayy`);
    assert.ok(!/dma/i.test(area.name_ar), `Area ${area.id} contains DMA in name_ar`);
    assert.ok(!/dma/i.test(area.source_note), `Area ${area.id} contains DMA in source_note`);
    if (area.boundary_status === 'pdf_traced') {
      assert.ok(area.rings.length >= 1 && area.rings[0].length >= 3, `Traced area ${area.id} missing polygon ring`);
    } else {
      assert.equal(area.rings.length, 0, `Point-only area ${area.id} must not invent polygon rings`);
    }
  }
});

test('all SimPy breaks, outages, pump fails, and shortages resolve valid camera coordinates and Arabic labels', () => {
  const design = DesignSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'design', 'design_v27-final.json'), 'utf-8')),
  );
  const results = ResultsSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'results.json'), 'utf-8')),
  );
  const ts = TimeseriesSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'timeseries.json'), 'utf-8')),
  );
  const derived = JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'derived.json'), 'utf-8'));
  const areas = RealAreasSchema.parse(
    JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'real_areas.json'), 'utf-8')),
  );
  const dataset = {
    design,
    results,
    derived,
    areas,
    basemapBounds: null,
    basemap2026Bounds: null,
    basemapAvailable: false,
    basemap2026Available: false,
    timeseries: ts,
    mtimes: {},
  } as LoadedDataset;

  const incidents = extractSimIncidents(ts);
  assert.ok(incidents.length > 0, 'Expected baseline timeseries to contain simulation incidents');
  const firstH = findFirstIncidentHour(ts);
  const firstActive = findActiveIncidentAtHour(incidents, firstH);
  assert.ok(firstActive !== null, 'findFirstIncidentHour must map to an active incident');

  for (const inc of incidents) {
    assert.ok(!/dma/i.test(inc.label), `Incident ${inc.id} label exposes DMA: ${inc.label}`);
    const coords = resolveAssetCoords(dataset, inc.asset, inc.dma);
    assert.ok(
      coords !== null && Number.isFinite(coords[0]) && Number.isFinite(coords[1]),
      `Failed to resolve ENU camera coordinates for ${inc.kind} asset=${inc.asset}`,
    );
  }
});

test('geo worker math packs area projections into Float32Array and projects roads.geojson off-thread format', () => {
  assert.equal(clampDpr(0.5), 1);
  assert.equal(clampDpr(1.5), 1.5);
  assert.equal(clampDpr(3.0), 2);
  assert.equal(clampDpr(Number.NaN), 1);

  const derived = JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'derived.json'), 'utf-8'));
  const areas = RealAreasSchema.parse(
    JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'real_areas.json'), 'utf-8')),
  );
  const origin = derived.meta.origin;
  const packed = computePackedAreaGeo(areas, derived.nodes, origin);

  assert.equal(packed.areaIds.length, 63);
  assert.ok(packed.anchorsF32 instanceof Float32Array);
  assert.equal(packed.anchorsF32.length, 63 * AREA_ANCHOR_STRIDE);
  assert.ok(packed.hullsF32 instanceof Float32Array && packed.hullsF32.length >= 6);
  assert.equal(packed.polyFC.features.length, 53);
  assert.equal(packed.ptFC.features.length, 10);

  const unpacked = unpackAreaAnchors(packed.areaIds, packed.anchorsF32, origin);
  assert.equal(unpacked.size, 63);

  const roadsText = fs.readFileSync(path.join(webRoot, 'public', 'geo', 'roads.geojson'), 'utf-8');
  const projectedRoads = projectGeoJsonToEnuF32(roadsText, origin);
  assert.equal(projectedRoads.featureCount, 3288);
  assert.ok(projectedRoads.positionsF32 instanceof Float32Array && projectedRoads.vertexCount > 5000);
  assert.ok(projectedRoads.hullF32 instanceof Float32Array && projectedRoads.hullF32.length >= 6);
});

test('TwinThreeScene stays under 40 active draw calls via instancing/merging and disposes cleanly', () => {
  const design = DesignSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'design', 'design_v27-final.json'), 'utf-8')),
  );
  const results = ResultsSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'results.json'), 'utf-8')),
  );
  const ts = TimeseriesSchema.parse(
    JSON.parse(fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'timeseries.json'), 'utf-8')),
  );
  const derived = JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'derived.json'), 'utf-8'));
  const areas = RealAreasSchema.parse(
    JSON.parse(fs.readFileSync(path.join(webRoot, 'src', 'data', 'real_areas.json'), 'utf-8')),
  );
  const dataset = {
    design,
    results,
    derived,
    areas,
    basemapBounds: null,
    basemap2026Bounds: null,
    basemapAvailable: false,
    basemap2026Available: false,
    timeseries: ts,
    mtimes: {},
  } as LoadedDataset;

  const twin = new TwinThreeScene(dataset);
  const est = twin.getDrawCallEstimate();
  assert.ok(
    est.activeDrawCalls <= 40,
    `Expected <= 40 draw calls, got ${est.activeDrawCalls} (instanced=${est.instancedBatches}, meshes=${est.individualMeshes})`,
  );
  twin.dispose();
});

test('csvExport escapes quotes/commas/newlines and builds valid BOM-prefixed CSV', async () => {
  const { escapeCsvCell, buildCsvContent } = await import('../src/lib/csvExport.ts');
  assert.equal(escapeCsvCell('plain'), 'plain');
  assert.equal(escapeCsvCell('a,b'), '"a,b"');
  assert.equal(escapeCsvCell('say "hi"'), '"say ""hi"""');
  assert.equal(escapeCsvCell(null), '');
  const csv = buildCsvContent(['id', 'name', 'val'], [['AREA-01', 'حي "الأول", شرق', 12.5]]);
  assert.ok(csv.startsWith('\uFEFFid,name,val\r\n'));
  assert.ok(csv.includes('AREA-01,"حي ""الأول"", شرق",12.5'));
});

test('Phase 1-5 generated analytics datasets are valid and preserve 63 real areas', () => {
  const resDir = path.join(repoRoot, 'simulation', 'results');
  const exp = JSON.parse(fs.readFileSync(path.join(resDir, 'experiments.json'), 'utf-8'));
  const val = JSON.parse(fs.readFileSync(path.join(resDir, 'validation_report.json'), 'utf-8'));
  const disp = JSON.parse(fs.readFileSync(path.join(resDir, 'dispatch_comparison.json'), 'utf-8'));
  const ctrl = JSON.parse(fs.readFileSync(path.join(resDir, 'control_comparison.json'), 'utf-8'));

  assert.equal(exp.experiments.length, 15, 'Expected 15 experiments (A-J)');
  assert.equal(exp.area_reliability_ranking.length, 63, 'Expected 63 official service areas in ranking');
  assert.equal(val.total_checks, 14);
  assert.equal(val.passed, 14);
  assert.equal(val.failed, 0);
  assert.equal(Object.keys(disp.dispatch_baseline).length, 4);
  assert.equal(Object.keys(ctrl.policies).length, 3);
});

test('break_13dec.json validates cleanly, passes TimeseriesSchema, and resolves BREAK-13DEC coordinates', () => {
  const b13 = JSON.parse(
    fs.readFileSync(path.join(repoRoot, 'simulation', 'results', 'break_13dec.json'), 'utf-8'),
  );
  assert.equal(b13.scenario_id, 'break_13dec');
  assert.equal(b13.primary.epanet_coupled, true);
  assert.equal(b13.primary.break_location.node_id, 'BREAK-13DEC');
  assert.ok(b13.primary.summary.break_cost_unmet_m3 > 1500);
  assert.deepEqual(Object.keys(b13.start_hour_variants).sort(), ['02:00', '09:00', '18:00']);
  const ts = TimeseriesSchema.parse(b13.primary.web_timeseries);
  assert.equal(ts.hourly.t.length, 24);
  assert.equal(ts.events[0].asset, 'BREAK-13DEC');
});

test('in-browser dynamic simulation engine runs real parameterized Monte Carlo and captures 135k capacity cliff', async () => {
  const { runBrowserSimulation } = await import('../src/lib/browserSim.ts');
  const design = JSON.parse(fs.readFileSync(path.join(repoRoot, 'design', 'design_v27-final.json'), 'utf-8'));
  const baseRun = await runBrowserSimulation(
    {
      population: 85344,
      break_scale: 1.0,
      n_repair_crews: 2,
      break_repair_mean_h: 6.0,
      n_reps: 1,
      seed: 1,
      hours: 720,
      warmup: 120,
      lost_pump_group: null,
      dma01_on_rh: false,
      power_outage: false,
      disable: [],
      control_policy: 'demand_aware',
      dispatch_policy: 'severity',
      enable_agents: false,
      n_tankers: 0,
    },
    undefined,
    design,
  );
  const highPopRun = await runBrowserSimulation(
    {
      population: 135000,
      break_scale: 1.0,
      n_repair_crews: 2,
      break_repair_mean_h: 6.0,
      n_reps: 1,
      seed: 1,
      hours: 720,
      warmup: 120,
      lost_pump_group: null,
      dma01_on_rh: false,
      power_outage: false,
      disable: [],
      control_policy: 'hysteresis',
      dispatch_policy: 'fcfs',
      enable_agents: false,
      n_tankers: 0,
    },
    undefined,
    design,
  );
  assert.equal(baseRun.timeseries.hourly.t.length, 720);
  assert.ok(
    highPopRun.monte_carlo.shortage_hours.mean > baseRun.monte_carlo.shortage_hours.mean + 50,
    `Expected 135k population cliff (${highPopRun.monte_carlo.shortage_hours.mean}h) >> baseline (${baseRun.monte_carlo.shortage_hours.mean}h)`,
  );
  assert.ok(highPopRun.monte_carlo.shortage_m3.mean > 5000);
});
