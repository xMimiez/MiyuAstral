// Paws and small beating hearts drift up through a soft pink glow.
fn hash(cell: vec2f) -> f32 {
    return fract(sin(dot(cell, vec2f(127.1, 311.7))) * 43758.5453);
}

fn turned(point: vec2f, angle: f32) -> vec2f {
    let c = cos(angle);
    let s = sin(angle);
    return vec2f(c * point.x - s * point.y, s * point.x + c * point.y);
}

// Below 1 inside the ellipse, above 1 outside.
fn oval(point: vec2f, center: vec2f, radius: vec2f, angle: f32) -> f32 {
    return length(turned(point - center, angle) / radius);
}

fn paw(point: vec2f, soft: f32) -> f32 {
    // Three ovals make the pad, a smooth minimum melts them together.
    let top = oval(point, vec2f(0.0, 0.20), vec2f(0.36, 0.36), 0.0);
    let left = oval(point, vec2f(-0.25, 0.48), vec2f(0.27, 0.25), 0.4);
    let right = oval(point, vec2f(0.25, 0.48), vec2f(0.27, 0.25), -0.4);
    let pad = -log(max(exp(-9.0 * top) + exp(-9.0 * left) + exp(-9.0 * right), 1e-30)) / 9.0;
    let outer = min(oval(point, vec2f(-0.72, -0.08), vec2f(0.19, 0.27), 0.45), oval(point, vec2f(0.72, -0.08), vec2f(0.19, 0.27), -0.45));
    let inner = min(oval(point, vec2f(-0.28, -0.52), vec2f(0.21, 0.31), 0.12), oval(point, vec2f(0.28, -0.52), vec2f(0.21, 0.31), -0.12));
    return 1.0 - smoothstep(1.0 - soft, 1.0 + soft, min(pad, min(outer, inner)));
}

fn heart(point: vec2f, soft: f32) -> f32 {
    let x = abs(point.x) * 1.15;
    let y = -point.y * 1.15 - sqrt(x) * 0.55 + 0.2;
    return 1.0 - smoothstep(0.75 - soft, 0.75 + soft, length(vec2f(x, y)));
}

// One layer of a grid that slides up; each square holds a paw, a heart or nothing.
fn layer(place: vec2f, columns: f32, seed: f32, time: f32) -> f32 {
    let grid = place * columns;
    let column = floor(grid.x);
    let row = grid.y + time * (0.05 + 0.03 * hash(vec2f(column, seed))) + hash(vec2f(seed, column)) * 9.0;
    let cell = vec2f(column + seed * 17.0, floor(row));
    let chance = hash(cell);
    let sway = 0.05 * sin(time * 0.35 + chance * 40.0);
    let away = vec2f(0.36 * (hash(cell + 3.1) - 0.5) + sway, 0.34 * (hash(cell + 7.7) - 0.5));
    let size = mix(0.15, 0.26, hash(cell + 1.3));
    let point = turned((vec2f(fract(grid.x), fract(row)) - 0.5 - away) / size, 0.9 * (hash(cell + 5.9) - 0.5) + sway);

    if (chance < 0.42) {
        return 0.0;
    }

    if (chance > 0.82) {
        let beat = 1.0 + 0.12 * pow(0.5 + 0.5 * sin(time * 1.6 + chance * 90.0), 6.0);
        return heart(point * 1.7 / beat, 0.06);
    }

    return paw(point, 0.05);
}

fn paint(at: vec2f, size: vec2f, time: f32) -> vec4f {
    let place = vec2f(at.x, at.y * size.y / size.x);
    let tall = size.y / size.x;
    let one = distance(place, vec2f(0.75 + 0.15 * sin(time * 0.11), tall * (0.2 + 0.08 * cos(time * 0.09))));
    let two = distance(place, vec2f(0.15 + 0.15 * cos(time * 0.08), tall * (0.75 + 0.08 * sin(time * 0.1))));
    let glow = vec2f(exp(-one * one * 3.5) * 0.20, exp(-two * two * 3.0) * 0.26);
    let front = layer(place, 3.0, 1.0, time);
    let far = layer(place + vec2f(0.13, 0.0), 5.0, 2.0, time * 0.8);
    let marks = front * 0.17 + far * (1.0 - front) * 0.11;
    let light = glow.x + glow.y + marks;
    let color = theme_color(0) * (glow.x + marks) + theme_color(1) * glow.y;
    return vec4f(color / max(light, 0.001), light);
}
