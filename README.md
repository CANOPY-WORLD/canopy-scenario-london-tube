# london_tube scenario data

Historical export from [the published source revision](https://github.com/SRST-by722/london-tube-walk-preview/tree/57f0d341270199a05de1373271496bb1787a0a83). The [standalone London Tube page](https://canopy-world.github.io/canopy-scenario-london-tube/) opens the interactive network. Select a station and platform, or choose two stations to replay an illustrative passenger journey.

Public availability does not grant a new blanket license: retain each source's notices and usage restrictions. Geometry derived from OpenStreetMap is © OpenStreetMap contributors and remains subject to the [Open Database Licence](https://www.openstreetmap.org/copyright).

Surface context follows CANOPY London. UK terrain data © Environment Agency copyright and/or database right 2015. The timetable contains public sector information from the Department for Transport's Bus Open Data Service under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). BoHan and the CANOPY group produced the representative station geometry and illustrative journeys. Timetable adjustments, vehicle positions and passenger motions are model outputs. The source notice is in the [published release](https://github.com/SRST-by722/london-tube-walk-preview/blob/57f0d341270199a05de1373271496bb1787a0a83/tour/sources.html).

## Run the page locally

Run `python3 -m http.server 8000` from the repository root and open `http://localhost:8000/`. Use a browser with WebGL 2 and gzip DecompressionStream support. The page loads the historical presentation modules and styles from the published upstream tour. That runtime is an online dependency and may change independently of this data snapshot. Tube network, train models and passenger replays resolve against the local snapshot. The overview also draws the [Imperial Corridor](https://github.com/CANOPY-WORLD/canopy-scenario-imperial-corridor-8km) street lanes and buildings. Its [surface profile](viewer/surface.json) pins each external file by path, stored size and SHA-256. Street lane heights and terrain-draped buildings share the original corridor coordinate frame. The cutaway keeps the rail network visible through the city.

The site ships a copy of the shared CANOPY surface module alongside its profile. The historical corridor-tools interface remains available in the [source presentation](https://srst-by722.github.io/london-tube-walk-preview/tour/).

## Verify the snapshot

Run `python3 tools/check_data.py` with Python 3.9 or newer. The catalog gives the immutable snapshot path, stored byte count and manifest hash. Each payload has a scenario-owned route. The source map records conversions and file identities.

## How this scenario was produced

The sources below refer to the published London Tube single-entry release at `57f0d341270199a05de1373271496bb1787a0a83`, station geometry revision 174, and its corrected passenger replay. The standalone `london_tube` presentation reads these historical assets. No registered Canopy Method generated this release. The candidate refers to the [registry at 6d0cbfc](https://github.com/CANOPY-WORLD/canopy/tree/6d0cbfc0b7e5a00495a8ef0c1c317c90213976ad/model/src/canopy/models/specs) and the [scenario guide at 19250671](https://github.com/CANOPY-WORLD/canopy-scenario-guide/tree/19250671b00faaeb010a25b2fa66d251663e57b8/docs).

## Scope and inputs

| Component | Inputs and output | CANOPY treatment |
| --- | --- | --- |
| Station and corridor geometry | OSM network, representative station shells, modelled depths, entrance street patches and London surface context. Station selector covers 53 stations. | Import a Geometry V1.1 run with per-platform transforms and source hashes. geometry.rasterize_glb@1.0.0 is a possible later conversion to a computational grid; geometry.heightfield@1.0.0 cannot recreate the station interiors. |
| Scheduled services | DfT Bus Open Data Service schedule for 25 June 2026. The historical pack contains 32 patterns, 556 trips, 3,661 stop events and 137 platform records, of which 136 have scheduled service at 52 stations. Kensington (Olympia) provides a static platform. | Import adjusted train trajectories and their original timetable provenance. The pinned registry contains no corresponding timetable or rail-operations Method. |
| Passenger journeys | 60,377 illustrative records including 3,919 corrected paths. The original street-to-street journey and on-demand itineraries use adjusted calls. | Import observed-in-file replay events with their modelled status. People, transfer times and passenger counts are illustrative. There is no registered passenger solver for these records. |
| Corridor tools | Earlier station/street context, scheduled and adjusted times, street and platform camera views. | Import only data required for those views. Rendering, camera controls and visibility filtering are presentation behaviour. |

OSM data require ODbL attribution. The timetable contains public sector information under OGL v3. London surface context has separate CANOPY/EA attribution. The group has authorised distribution of these project-generated data under their source conditions. Keep asset-level credits with the distribution inventory; see the [published source notice](https://github.com/SRST-by722/london-tube-walk-preview/blob/57f0d341270199a05de1373271496bb1787a0a83/tour/sources.html).

## Coordinate frames and geometry

The source platform has centre `c = (east,north,height)` in metres and shell heading θ in radians. Convert its centre to display axes `c′ = (east,height,−north)`. For a local glTF point q, its display position is `c′ + Ry(θ) q`. The shell's shared meshes are instantiated in this local frame; an indexed exclusion list removes the specified source nodes. The cutaway filter uses source material/node semantics and vertex colours to remove section walls while keeping the street and station fabric. Reconstruct the frame before computing bounds. A stored local vertex or train-head distance alone cannot locate a station.

For track cross sections, take the normalized horizontal tangents before and after each centreline sample. Sum them, normalize and rotate 90° to obtain the local transverse axis. Add the section's lateral and vertical offsets in metres, then connect neighbouring sections. `tour/ride-track.js` contains the dimensions and duplicate-point handling. Station placement and per-platform cases are in `tour/viewer.js` (stationFrame/chooseStation), `tour/soil.mjs`, `tour/stations/*.json.gz` and `tour/models/*.glb.gz`. Interior geometry and spacing reflect modelling choices; each transform needs a numeric round-trip check against the source.

## Timetable and train motion

The service bundle records the rule `dwell_v2`. Scheduled dwell is raised to at least 30 s, centred on the feed call when feasible. The historical fit adjusts conflicting call midpoints by least-squares isotonic fitting so that prescribed dwell and feasible running times fit. Read the recorded arrival, departure and door times for each service. The release records the rule and its results; replay alone does not reproduce the original feed conversion.

For one recorded segment with start time a and end time b in seconds, starting chainage s₀ in metres, initial velocity v₀ in m/s and acceleration A in m/s², let τ = min(t,b)−a. Head chainage is s₀ + v₀τ + Aτ²/2. The stored rule uses acceleration and braking magnitudes of 1.0 m/s², speed cap 22 m/s and a nominal head offset of 51 m ahead of the centre. Door opening spans 2–4 s after arrival. Closing spans 3.5–1.5 s before departure. Keep the recorded terminal direction and pattern-specific chainage.

Along the 3-D track polyline, cumulative segment lengths are sᵢ = Σ‖pⱼ₊₁−pⱼ‖. For chainage s in segment i, the interpolant is pᵢ + (pᵢ₊₁−pᵢ)(s−sᵢ)/(sᵢ₊₁−sᵢ). The implementation clamps to the available path and handles zero-length segments. The viewer window starts at 28,500 s and ends at 32,400 s on the service clock. A playback multiplier changes display speed only. Parameters and segments are in `tour/data/service.json.gz`; the implementation is `tour/trains.js` (Path.at, headAt), with window selection in `tour/viewer.js`.

## Journeys and boarding

The planner constructs directed rides from chronologically compatible calls of the same trip. A transfer may board when its door event allows arrival from the previous leg plus at least 90 s. It retains earlier feasible arrivals. A change between station platforms uses a presentation cut; a connecting walking route has not been surveyed. The source handles the tagged South Kensington–Knightsbridge replay separately. See `tour/journey-planner.js`, `tour/meeting.js` and `tour/ride-stops.js`.

For a walking leg of polyline length L metres and duration Δt seconds, speed is L/max(10⁻⁶,Δt) m/s. At replay time t, interpolate by distance along the leg. A hold leg keeps a fixed position in its declared station or carriage frame. Doorway floor height transitions linearly between platform and carriage heights across a 0.12 m band centred on the threshold. The drawing code uses representative body motion; it supplies no passenger-flow measurements. The release stores corrected leg geometry in `tour/passengers/`; `tour/passengers.js` implements legState and floorY.

## Relationship to the London scenario

Changes #37 and #38 already integrated 53 stations into London. An independent Tube scenario describes network/service time, station visits and passenger journeys. Compare the proposed payloads against London's pinned distribution inventory by content hash and record both shared bytes and changed records. The current contract resolves Asset references within a single scenario. Bind a Tube-owned descriptor to reviewed bytes and record their exact upstream identity wherever reuse is necessary. The shared CANOPY catalog opens the independent London Tube page. Its HTML binds the historical presentation to this snapshot.

## Repository placement and checks

The main repository's `scenario/london_tube/` owns English scenario metadata, read-only presentation choices and any future registered task requests. Reusable scientific algorithms, if introduced and approved, belong under `model/src/` with a versioned spec and `model/<model>/<method>/README.md` covering equations, inputs, parameters and numerical checks. The scenario data repository holds approved immutable snapshots with path, byte count, SHA-256 and route, a verification script and a production README. The retained project archive holds the release hashes used for local review.

Before import acceptance, independently verify per-platform frame transforms and bounds, monotone event times, dwell and speed constraints, boarding only the matching service, unit-preserving geometry and the static-platform case. Preserve unavailable times and distinguish adjusted calls from the source timetable.
