#define_import_path cyberpunk_pdr::street_fixture_reflections

// Sample the finite luminous faces in vestibule_portal.py along the reflected eye ray.
// Roughness broadens their projected footprints. The area ratio conserves the
// energy of narrow tubes. This radiance belongs only to the receiving surface.
fn streetPanel(hit: vec2<f32>, halfSize: vec2<f32>, blur: f32) -> f32 {
    let distance = max(abs(hit) - halfSize, vec2<f32>(0.0)) / blur;
    let area = halfSize / (halfSize + vec2<f32>(blur * 0.56));
    return exp(-dot(distance, distance)) * area.x * area.y;
}

fn streetLampWall(p: vec3<f32>, ray: vec3<f32>, z: f32, rear: bool, spread: f32) -> vec3<f32> {
    if (abs(ray.z) < 0.022) { return vec3<f32>(0.0); }
    let t = (z - p.z) / ray.z;
    if (t <= 0.035 || t > 14.0) { return vec3<f32>(0.0); }
    let xy = (p + ray * t).xy;
    let blur = 0.015 + t * spread;
    let centre = select(vec2<f32>(1.798, 1.805), vec2<f32>(2.039, 1.735), rear);
    let tube = vec2<f32>(abs(xy.x), xy.y) - centre;
    let height = select(1.0, 1.23, rear);
    var rods = streetPanel(tube, vec2<f32>(0.023, 0.50 * height), blur);
    rods += streetPanel(vec2<f32>(abs(tube.x) - 0.065, tube.y),
        vec2<f32>(0.022, 0.39 * height), blur);
    var radiance = rods * vec3<f32>(8.8, 5.9, 3.25);
    if (!rear) {
        // Copper-lit returns just outside the near jambs and below the canopy.
        // Include their broad reflected tone between the narrow images of the tubes.
        let returnPanel = streetPanel(vec2<f32>(abs(xy.x) - 2.19, xy.y - 1.48),
            vec2<f32>(.47, 1.38), .065 + blur);
        let lintel = streetPanel(xy - vec2<f32>(0.,2.85),vec2<f32>(1.64,.095),blur);
        radiance += returnPanel * vec3<f32>(.39,.27,.17) + lintel * vec3<f32>(.34,.24,.16);
    }
    if (rear) {
        let glazing = streetPanel(xy - vec2<f32>(0.0, 2.42), vec2<f32>(1.54, 0.32), blur);
        radiance += glazing * vec3<f32>(1.35, 0.59, 0.115);
    }
    return radiance;
}

fn streetFixtureRadiance(p: vec3<f32>, ray: vec3<f32>, roughness: f32) -> vec3<f32> {
    let spread = 0.020 + roughness * roughness * 1.8;
    var radiance = streetLampWall(p, ray, 6.995, true, spread)
                 + streetLampWall(p, ray, 3.255, false, spread);
    if (ray.y > 0.06) {
        let t = (2.785 - p.y) / ray.y;
        let xz = (p + t * ray).xz;
        if (t > 0.03 && t < 14.0) {
            let footprint = 0.02 + t * spread;
            radiance += streetPanel(xz - vec2<f32>(0., 3.50), vec2<f32>(1.30, .31), footprint)
                      * vec3<f32>(1.60, .76, .21);
            let downlight = vec2<f32>(abs(xz.x) - .79, abs(xz.y - 5.385) - 1.085);
            radiance += streetPanel(downlight, vec2<f32>(.135, .013), footprint) * vec3<f32>(4., 2.7, 1.7);
        }
    }
    return radiance;
}
