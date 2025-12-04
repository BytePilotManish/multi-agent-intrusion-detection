import { useEffect, useRef } from 'react';

const GaugeChart = ({ value, max = 10, label = 'Threat Level', size = 200 }) => {
  const canvasRef = useRef(null);
  const percentage = Math.min((value / max) * 100, 100);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(centerX, centerY) - 20;
    const startAngle = Math.PI;
    const endAngle = 0;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw background arc
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, startAngle, endAngle);
    ctx.strokeStyle = 'rgba(58, 63, 71, 0.3)';
    ctx.lineWidth = 20;
    ctx.lineCap = 'round';
    ctx.stroke();

    // Draw value arc
    const valueAngle = startAngle + (endAngle - startAngle) * (percentage / 100);
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, startAngle, valueAngle);
    
    // Color based on value
    let color;
    if (value >= 8) color = '#FF006E'; // Red
    else if (value >= 6) color = '#FFBE0B'; // Yellow
    else if (value >= 4) color = '#00E5FF'; // Cyan
    else color = '#00FF88'; // Green

    ctx.strokeStyle = color;
    ctx.lineWidth = 20;
    ctx.lineCap = 'round';
    ctx.shadowBlur = 20;
    ctx.shadowColor = color;
    ctx.stroke();
    ctx.shadowBlur = 0;

    // Draw value text
    ctx.fillStyle = '#FFFFFF';
    ctx.font = 'bold 36px Inter';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(value.toFixed(1), centerX, centerY - 10);

    // Draw label
    ctx.fillStyle = '#3A3F47';
    ctx.font = '14px Inter';
    ctx.fillText(label, centerX, centerY + 30);
  }, [value, max, label, percentage]);

  return (
    <div className="flex flex-col items-center">
      <canvas
        ref={canvasRef}
        width={size}
        height={size / 2 + 40}
        className="drop-shadow-2xl"
      />
    </div>
  );
};

export default GaugeChart;

