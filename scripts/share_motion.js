const canvas = document.querySelector("canvas"),
  ctx = canvas.getContext("2d", { alpha: false }),
  W = 1200,
  H = 675;
const clip = (n) => Math.max(0, Math.min(1, n)),
  ease = (n) => n * n * (3 - 2 * n),
  tau = 2 * Math.PI;
const images = {};
let draw;
const c = ctx,
  paper = "#fbfaf6";
async function start() {
  const sources = {
    poster: "./en-claro.jpg",
    ...Object.fromEntries(
      ["sol", "agua", "montanas", "cielo"].map((n) => [n, "./" + n + ".webp"]),
    ),
  };
  await Promise.all(
    Object.entries(sources).map(async ([k, u]) => {
      const img = new Image();
      img.src = u;
      await img.decode();
      images[k] = img;
    }),
  );
  draw = andes;
  const tile = document.createElement("canvas");
  tile.width = 1200;
  tile.height = 460;
  tile.getContext("2d").drawImage(images.agua, -230, 0, 1660, 460);
  images.lake = tile;
}
function frame(t) {
  c.save();
  c.imageSmoothingQuality = "high";
  c.fillStyle = paper;
  c.fillRect(0, 0, 1200, 630);
  draw(t);
  c.restore();
  return canvas.toDataURL("image/jpeg", 0.967);
}
function andes(t) {
  const a = t * tau,
    day = (1 - Math.cos(a)) / 2;
  c.drawImage(images.poster, 0, 0, 1200, 205, 0, 0, 1200, 205);
  c.save();
  c.translate(0, 178);
  c.drawImage(images.cielo, -230 + 21 * Math.sin(a), 0, 1660, 460);
  c.save();
  c.translate(600, 285 + 65 - 93 * day);
  c.scale(0.9 + day * 0.1, 0.9 + day * 0.1);
  c.drawImage(images.sol, -830, -285, 1660, 460);
  c.restore();
  c.drawImage(images.montanas, -230, 0, 1660, 460);
  c.drawImage(images.lake, 0, 0, 1200, 317, 0, 0, 1200, 317);
  for (let y = 317; y < 460; y++) {
    const w = clip((y - 317) / 70),
      sx = w * (6 * Math.sin(0.23 * y + 2 * a) + 4 * Math.sin(0.63 * y - a));
    c.drawImage(images.lake, 0, y, 1200, 1, sx, y, 1200, 1);
  }
  const grad = c.createLinearGradient(0, 386, 0, 462);
  grad.addColorStop(0, "#fbfaf600");
  grad.addColorStop(1, paper);
  c.fillStyle = grad;
  c.fillRect(0, 386, 1200, 76);
  for (let j = 0; j < 23; j++) {
    let x = 600 + Math.sin(87 * j) * ((j * 29) % 74),
      y = 335 + j * 4 + 2 * Math.sin(a * 2 + j);
    c.globalAlpha =
      (0.25 + day * 0.7) * Math.pow((1 + Math.cos(j * 8 + a * 3)) / 2, 3);
    c.fillStyle = "#fffbed";
    c.fillRect(x - 11, y, 22 + 8 * Math.cos(j), 2.1);
  }
  c.restore();
}
