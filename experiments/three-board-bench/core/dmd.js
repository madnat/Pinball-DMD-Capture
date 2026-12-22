function drawDmd(canvas, levelAt) {
  const context = canvas.getContext("2d");
  const columns = arguments[2] ?? 128;
  const rows = arguments[3] ?? 32;
  const pitch = canvas.width / columns;
  const radius = pitch * 0.37;
  const panelColor = "#100805";
  const dotPalette = ["#28140d", "#88340e", "#cc5011", "#ff781c"];
  const paths = dotPalette.map(() => new Path2D());
  for (let i = 0; i < columns * rows; i++) {
    const level = levelAt(i);
    const x = (i % columns + 0.5) * pitch;
    const y = (Math.floor(i / columns) + 0.5) * pitch;
    paths[level].moveTo(x + radius, y);
    paths[level].arc(x, y, radius, 0, 2 * Math.PI);
  }
  context.fillStyle = panelColor;
  context.fillRect(0, 0, canvas.width, canvas.height);
  for (let level = 0; level < dotPalette.length; level++) {
    context.fillStyle = dotPalette[level];
    context.fill(paths[level]);
  }
}
