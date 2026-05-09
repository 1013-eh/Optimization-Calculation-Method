/**
 * Draws the feasible region, constraint lines, corner points, and optimal point.
 */
function drawSimplexGraph(canvasId, data, nVars, nCons) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;

  const PAD = { top: 40, right: 40, bottom: 60, left: 70 };
  const plotW = W - PAD.left - PAD.right;
  const plotH = H - PAD.top - PAD.bottom;

  // --- Determine axis range ---
  const feasible = data.corner_points.filter(p => p.feasible);
  let maxX = 10, maxY = 10;
  feasible.forEach(p => {
    maxX = Math.max(maxX, p.x * 1.3);
    maxY = Math.max(maxY, p.y * 1.3);
  });
  // Also check RHS values
  data.constraints && data.constraints;
  maxX = Math.ceil(maxX / 10) * 10 + 10;
  maxY = Math.ceil(maxY / 10) * 10 + 10;

  function toCanvas(x, y) {
    return {
      cx: PAD.left + (x / maxX) * plotW,
      cy: PAD.top + plotH - (y / maxY) * plotH
    };
  }

  ctx.clearRect(0, 0, W, H);

  // Background
  ctx.fillStyle = '#f8fffe';
  ctx.fillRect(0, 0, W, H);

  // Grid
  ctx.strokeStyle = '#dde8e4';
  ctx.lineWidth = 1;
  const gridStepX = maxX / 10;
  const gridStepY = maxY / 10;
  for (let gx = 0; gx <= maxX; gx += gridStepX) {
    const { cx } = toCanvas(gx, 0);
    ctx.beginPath(); ctx.moveTo(cx, PAD.top); ctx.lineTo(cx, PAD.top + plotH); ctx.stroke();
  }
  for (let gy = 0; gy <= maxY; gy += gridStepY) {
    const { cy } = toCanvas(0, gy);
    ctx.beginPath(); ctx.moveTo(PAD.left, cy); ctx.lineTo(PAD.left + plotW, cy); ctx.stroke();
  }

  // --- Shade feasible region ---
  const fPts = feasible.slice().sort((a, b) => {
    const angA = Math.atan2(a.y - 0, a.x - 0);
    const angB = Math.atan2(b.y - 0, b.x - 0);
    return angA - angB;
  });

  if (fPts.length > 2) {
    // Convex hull-like ordering around centroid
    const cx0 = fPts.reduce((s, p) => s + p.x, 0) / fPts.length;
    const cy0 = fPts.reduce((s, p) => s + p.y, 0) / fPts.length;
    fPts.sort((a, b) => Math.atan2(a.y - cy0, a.x - cx0) - Math.atan2(b.y - cy0, b.x - cx0));

    ctx.beginPath();
    fPts.forEach((p, i) => {
      const { cx, cy } = toCanvas(p.x, p.y);
      if (i === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
    });
    ctx.closePath();
    ctx.fillStyle = 'rgba(72, 199, 142, 0.18)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(72, 199, 142, 0.5)';
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  // --- Draw constraint lines ---
  const lineColors = ['#3b82f6', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4', '#ef4444', '#10b981', '#f97316'];
  if (data.constraints) {
    data.constraints.forEach((con, i) => {
      const a = parseFloat(con.coeffs[0]);
      const b = parseFloat(con.coeffs[1]);
      const c = parseFloat(con.rhs);
      ctx.strokeStyle = lineColors[i % lineColors.length];
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 3]);
      ctx.beginPath();
      // Draw from x=0 to x=maxX
      let pts = [];
      if (Math.abs(b) > 1e-9) {
        pts.push({ x: 0, y: c / b });
        pts.push({ x: maxX, y: (c - a * maxX) / b });
      } else if (Math.abs(a) > 1e-9) {
        pts.push({ x: c / a, y: 0 });
        pts.push({ x: c / a, y: maxY });
      }
      if (pts.length === 2) {
        const p1 = toCanvas(pts[0].x, pts[0].y);
        const p2 = toCanvas(pts[1].x, pts[1].y);
        ctx.moveTo(p1.cx, p1.cy);
        ctx.lineTo(p2.cx, p2.cy);
        ctx.stroke();
        // Label at midpoint
        const mx = (pts[0].x + pts[1].x) / 2;
        const my = (pts[0].y + pts[1].y) / 2;
        const mp = toCanvas(Math.min(mx, maxX * 0.85), Math.min(my, maxY * 0.85));
        ctx.fillStyle = lineColors[i % lineColors.length];
        ctx.font = 'bold 12px Outfit, sans-serif';
        ctx.fillText(`D${i+1}`, mp.cx + 4, mp.cy - 4);
      }
      ctx.setLineDash([]);
    });
  }

  // --- Axes ---
  ctx.strokeStyle = '#1e3a2f';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(PAD.left, PAD.top); ctx.lineTo(PAD.left, PAD.top + plotH);
  ctx.lineTo(PAD.left + plotW, PAD.top + plotH);
  ctx.stroke();

  // Axis labels
  ctx.fillStyle = '#1e3a2f';
  ctx.font = 'bold 14px Outfit, sans-serif';
  ctx.fillText('Y', PAD.left - 10, PAD.top - 12);
  ctx.fillText('X', PAD.left + plotW + 8, PAD.top + plotH + 5);

  // Tick marks & numbers
  ctx.font = '11px DM Mono, monospace';
  ctx.fillStyle = '#555';
  for (let gx = 0; gx <= maxX; gx += gridStepX) {
    if (gx === 0) continue;
    const { cx, cy } = toCanvas(gx, 0);
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy + 5); ctx.stroke();
    ctx.fillText(Math.round(gx), cx - 10, cy + 18);
  }
  for (let gy = 0; gy <= maxY; gy += gridStepY) {
    if (gy === 0) continue;
    const { cx, cy } = toCanvas(0, gy);
    ctx.beginPath(); ctx.moveTo(cx - 5, cy); ctx.lineTo(cx, cy); ctx.stroke();
    ctx.fillText(Math.round(gy), cx - 40, cy + 4);
  }

  // Origin
  ctx.font = '11px DM Mono, monospace';
  ctx.fillStyle = '#555';
  ctx.fillText('O', PAD.left - 18, PAD.top + plotH + 16);

  // --- Corner points ---
  const pointLabels = 'OABCDEFGHIJKLMNOPQRSTUVWXYZ';
  let labelIdx = 1;

  // Draw origin O
  const orig = toCanvas(0, 0);
  ctx.beginPath();
  ctx.arc(orig.cx, orig.cy, 5, 0, Math.PI * 2);
  ctx.fillStyle = '#555';
  ctx.fill();

  feasible.forEach(p => {
    const { cx, cy } = toCanvas(p.x, p.y);
    const label = pointLabels[labelIdx++] || '?';

    if (p.optimal) {
      // Outer glow ring
      ctx.beginPath();
      ctx.arc(cx, cy, 12, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(239,68,68,0.15)';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(cx, cy, 7, 0, Math.PI * 2);
      ctx.fillStyle = '#ef4444';
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 2;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#ef4444';
      ctx.font = 'bold 13px Outfit, sans-serif';
      ctx.fillText(`${label} (${p.x}; ${p.y})`, cx + 10, cy - 10);
    } else {
      ctx.beginPath();
      ctx.arc(cx, cy, 5, 0, Math.PI * 2);
      ctx.fillStyle = '#3b82f6';
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 1.5;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#3b82f6';
      ctx.font = '12px Outfit, sans-serif';
      ctx.fillText(label, cx + 7, cy - 6);
    }
  });

  // "Domaine faisable" label in center of feasible region
  if (fPts.length > 1) {
    const cx0 = fPts.reduce((s, p) => s + p.x, 0) / fPts.length;
    const cy0 = fPts.reduce((s, p) => s + p.y, 0) / fPts.length;
    const { cx, cy } = toCanvas(cx0, cy0);
    ctx.fillStyle = 'rgba(30,58,47,0.65)';
    ctx.font = 'bold 13px Outfit, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Domaine faisable', cx, cy - 8);
    ctx.font = '11px Outfit, sans-serif';
    ctx.fillText(`${fPts.length + 1} sommets`, cx, cy + 10);
    ctx.textAlign = 'left';
  }

  // Optimal solution label
  const opt = feasible.find(p => p.optimal);
  if (opt) {
    const { cx, cy } = toCanvas(opt.x * 0.5 + 1, opt.y * 0.3 + 1);
    ctx.fillStyle = '#ef4444';
    ctx.font = 'bold 12px Outfit, sans-serif';
    ctx.fillText(`Sommet solution: (${opt.x}; ${opt.y})`, PAD.left + 10, PAD.top + plotH - 15);
  }
}
