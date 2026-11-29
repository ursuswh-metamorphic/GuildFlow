// Original field-survey prints. Coordinates describe paper, engraving and folded strata.
export function drawPrint(canvas, edition) {
  const ctx = canvas.getContext("2d");
  const w = (canvas.width = 980),
    h = (canvas.height = 600);
  let seed = 8841;
  const random = () =>
    (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  function polygon(points, fill, stroke) {
    ctx.beginPath();
    points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.closePath();
    if (fill) {
      ctx.fillStyle = fill;
      ctx.fill();
    }
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.stroke();
    }
  }
  function disc(x, y, r, fill) {
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, 2 * Math.PI);
    ctx.fill();
  }
  function ridge(x, depth) {
    return (
      280 +
      depth * 54 +
      Math.sin(x / 165 + depth * 0.69) * 66 +
      Math.cos(x / 81 + depth * 0.48) * 34 +
      Math.sin(x / 335 - depth * 0.8) * 54
    );
  }
  if (edition === "studio") {
    ctx.fillStyle = "#f4c5aa";
    ctx.fillRect(0, 0, w, h);
    disc(590, 210, 132, "#f05b30");
    for (let i = 0; i < 7; i++) {
      const top = [];
      for (let x = -4; x <= w + 4; x += 4) top.push([x, ridge(x, i)]);
      polygon(
        [...top, [w, h], [0, h]],
        [
          "#ceb5d8",
          "#9888b6",
          "#766598",
          "#594779",
          "#423461",
          "#302641",
          "#251b35",
        ][i],
      );
      ctx.strokeStyle = i % 2 ? "#d4bad8" : "#f5d7c3";
      ctx.lineWidth = 1.4;
      for (let line = 2; line < 51; line += 6) {
        ctx.beginPath();
        top.forEach(([x, y], j) =>
          j
            ? ctx.lineTo(x, y + line + Math.sin(x / 65) * line * 0.18)
            : ctx.moveTo(x, y + line),
        );
        ctx.stroke();
      }
    }
  } else if (edition === "ledger") {
    ctx.fillStyle = "#dce7d6";
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(485, 300);
    for (let ring = 0; ring < 66; ring++) {
      ctx.strokeStyle = ring % 6 === 0 ? "#274c3d" : "#738d71";
      ctx.lineWidth = ring % 6 === 0 ? 2 : 1;
      ctx.beginPath();
      for (let i = 0; i <= 720; i++) {
        const a = (i * Math.PI) / 360;
        const r =
          72 +
          ring * 1.85 +
          Math.cos(8 * a + ring * 0.044) * 13 +
          Math.sin(15 * a - ring * 0.03) * 5;
        const x = Math.cos(a) * r * 1.88,
          y = Math.sin(a) * r;
        i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
      }
      ctx.closePath();
      ctx.stroke();
    }
    ctx.fillStyle = "#e9efdf";
    ctx.beginPath();
    ctx.ellipse(0, 0, 139, 78, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.clip();
    disc(26, -26, 20, "#42664b");
    for (let j = 0; j < 42; j++) {
      ctx.strokeStyle = "#3b5742";
      ctx.beginPath();
      for (let x = -145; x < 145; x += 3) {
        let y =
          16 +
          22 * Math.sin(x / 39 + j * 0.012) +
          14 * Math.cos(x / 21) +
          j * 2;
        x === -145 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.restore();
  } else {
    ctx.fillStyle = "#bfd9ed";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#91b1ca";
    ctx.lineWidth = 1;
    for (let x = -h * 2; x < w + h * 2; x += 65) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x + h * 1.75, h);
      ctx.moveTo(x, 0);
      ctx.lineTo(x - h * 1.75, h);
      ctx.stroke();
    }
    const project = (x, y, z) => [
      490 + (x - y) * 40,
      130 + (x + y) * 18 - z * 22,
    ];
    for (let x = -1; x < 8; x++)
      for (let y = -1; y < 8; y++) {
        const z = Math.max(
          1,
          Math.round(
            6.2 * Math.exp(-((x - 3) ** 2 + (y - 3) ** 2) / 10) +
              Math.sin(x * 1.4 + y * 0.7),
          ),
        );
        const a = project(x, y, z),
          b = project(x + 1, y, z),
          c = project(x + 1, y + 1, z),
          d = project(x, y + 1, z);
        polygon(
          [b, c, project(x + 1, y + 1, 0), project(x + 1, y, 0)],
          "#25385f",
          "#25385f",
        );
        polygon(
          [d, c, project(x + 1, y + 1, 0), project(x, y + 1, 0)],
          "#426495",
          "#25385f",
        );
        polygon(
          [a, b, c, d],
          z > 5 ? "#e1ed86" : z > 3 ? "#a9c5da" : "#88a9cf",
          "#314467",
        );
        for (let l = 1; l < z; l++) {
          polygon(
            [
              project(x, y + 1, l),
              project(x + 1, y + 1, l),
              project(x + 1, y + 1, l + 0.04),
            ],
            "#97b0cf",
          );
        }
      }
  }
  for (let i = 0; i < 24500; i++) {
    ctx.fillStyle =
      random() > 0.52 ? "rgba(255,255,245,.16)" : "rgba(30,22,37,.10)";
    ctx.fillRect(random() * w, random() * h, 1.4, 1.4);
  }
}
