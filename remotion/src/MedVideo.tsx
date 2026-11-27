import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  spring,
} from 'remotion';

export type Scene = {
  texto: string;
  titulo: string;
  icone: string;
  corFundo: string;
  corAcc: string;
  tipo: 'intro' | 'passos' | 'formula' | 'comparacao' | 'exemplo' | 'valores' | 'encerramento';
  palavrasChave: string[];
  audioSrc: string;
  durFrames: number;
};

type Props = { scenes: Scene[] };

// --- Componentes visuais por tipo ---

const Onda: React.FC<{ cor: string }> = ({ cor }) => {
  const frame = useCurrentFrame();
  const offset = frame * 1.5;
  return (
    <svg viewBox="0 0 1280 200" style={{ position: 'absolute', bottom: 60, width: '100%' }}>
      <path
        d={`M0,100 Q${320 + Math.sin(offset * 0.02) * 40},${40 + Math.sin(offset * 0.015) * 30} 640,100 T1280,100`}
        fill="none" stroke={cor} strokeWidth="3" opacity="0.35"
      />
      <path
        d={`M0,130 Q${320 + Math.sin(offset * 0.018) * 50},${70 + Math.sin(offset * 0.012) * 25} 640,130 T1280,130`}
        fill="none" stroke={cor} strokeWidth="1.5" opacity="0.18"
      />
    </svg>
  );
};

const PassosDiagrama: React.FC<{ cor: string; frame: number }> = ({ cor, frame }) => {
  const passos = ['1', '2', '3', '4', '5'];
  return (
    <svg viewBox="0 0 700 160" style={{ position: 'absolute', bottom: 130, left: '50%', transform: 'translateX(-50%)', width: 700 }}>
      <defs>
        <marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
          <path d="M0,0 L6,3 L0,6" fill="none" stroke={cor} strokeWidth="1.5" />
        </marker>
      </defs>
      {passos.map((n, i) => {
        const delay = i * 6;
        const opacity = Math.min(1, Math.max(0, (frame - delay) / 10));
        return (
          <g key={i} opacity={opacity}>
            <circle cx={70 + i * 140} cy={80} r={38}
              fill={cor} fillOpacity={0.12 + i * 0.03} stroke={cor} strokeWidth={2.5} />
            <text x={70 + i * 140} y={88} textAnchor="middle"
              fontSize={28} fontWeight="bold" fill={cor}>{n}</text>
            {i < 4 && (
              <line x1={108 + i * 140} y1={80} x2={172 + i * 140} y2={80}
                stroke={cor} strokeWidth={3} opacity={0.6} markerEnd="url(#arr)" />
            )}
          </g>
        );
      })}
    </svg>
  );
};

const ComparacaoDiagrama: React.FC<{ cor: string; frame: number }> = ({ cor, frame }) => {
  const scale = spring({ frame, fps: 30, config: { damping: 14 } });
  return (
    <svg viewBox="0 0 700 200" style={{ position: 'absolute', bottom: 130, left: '50%', transform: 'translateX(-50%)', width: 700 }}>
      <g transform={`scale(${scale})`} style={{ transformOrigin: '350px 100px' }}>
        <rect x={20} y={20} width={280} height={160} rx={16}
          fill={cor} fillOpacity={0.1} stroke={cor} strokeWidth={2} />
        <rect x={400} y={20} width={280} height={160} rx={16}
          fill="#f472b6" fillOpacity={0.1} stroke="#f472b6" strokeWidth={2} />
        <text x={160} y={85} textAnchor="middle" fontSize={52} fill={cor}>↑</text>
        <text x={540} y={85} textAnchor="middle" fontSize={52} fill="#f472b6">↓</text>
        <text x={160} y={138} textAnchor="middle" fontSize={20} fill={cor} opacity={0.8}>Acidose</text>
        <text x={540} y={138} textAnchor="middle" fontSize={20} fill="#f472b6" opacity={0.8}>Alcalose</text>
        <line x1={350} y1={10} x2={350} y2={190} stroke="white" strokeWidth={1.5} strokeDasharray="8,5" opacity={0.25} />
        <text x={350} y={112} textAnchor="middle" fontSize={22} fill="white" opacity={0.35}>VS</text>
      </g>
    </svg>
  );
};

const FormulaBox: React.FC<{ cor: string; frame: number }> = ({ cor, frame }) => {
  const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: 'clamp' });
  const translateY = interpolate(frame, [0, 20], [30, 0], { extrapolateRight: 'clamp' });
  return (
    <svg viewBox="0 0 700 160" style={{
      position: 'absolute', bottom: 140, left: '50%',
      transform: `translateX(-50%) translateY(${translateY}px)`,
      width: 700, opacity
    }}>
      <rect x={20} y={15} width={660} height={130} rx={16}
        fill={cor} fillOpacity={0.08} stroke={cor} strokeWidth={2} strokeDasharray="10,5" />
      <text x={350} y={75} textAnchor="middle" fontFamily="monospace" fontSize={28} fill={cor} opacity={0.95}>
        pCO₂ esperado = 1.5 × HCO₃⁻ + 8
      </text>
      <text x={350} y={118} textAnchor="middle" fontSize={18} fill={cor} opacity={0.5}>
        Fórmula de Winters  (±2 mmHg)
      </text>
    </svg>
  );
};

const ExemploBox: React.FC<{ cor: string; frame: number }> = ({ cor, frame }) => {
  const items = ['pH: 7.25  →  Acidemia', 'HCO₃⁻: 12  →  Acidose metabólica', 'Anion Gap: 28  →  Elevado'];
  return (
    <svg viewBox="0 0 700 200" style={{ position: 'absolute', bottom: 110, left: '50%', transform: 'translateX(-50%)', width: 700 }}>
      <rect x={15} y={10} width={670} height={180} rx={16}
        fill="none" stroke={cor} strokeWidth={2} strokeDasharray="12,6" opacity={0.6} />
      <text x={40} y={52} fontSize={20} fill={cor} opacity={0.75} fontWeight="600">📋 CASO CLÍNICO</text>
      <line x1={30} y1={65} x2={670} y2={65} stroke={cor} strokeWidth={1} opacity={0.3} />
      {items.map((item, i) => {
        const delay = i * 10;
        const op = Math.min(1, Math.max(0, (frame - delay) / 12));
        return (
          <g key={i} opacity={op}>
            <circle cx={45} cy={100 + i * 38} r={7} fill={cor} opacity={0.7} />
            <text x={65} y={106 + i * 38} fontSize={18} fill="white" opacity={0.85}>{item}</text>
          </g>
        );
      })}
    </svg>
  );
};

const ValoresBox: React.FC<{ cor: string; frame: number }> = ({ cor, frame }) => {
  const items = [
    { label: 'pH', normal: '7.35 – 7.45' },
    { label: 'pCO₂', normal: '35 – 45 mmHg' },
    { label: 'HCO₃⁻', normal: '22 – 26 mEq/L' },
  ];
  return (
    <svg viewBox="0 0 700 190" style={{ position: 'absolute', bottom: 120, left: '50%', transform: 'translateX(-50%)', width: 700 }}>
      {items.map((item, i) => {
        const delay = i * 8;
        const w = Math.min(460, Math.max(0, (frame - delay) * 20));
        return (
          <g key={i}>
            <text x={30} y={42 + i * 56} fontSize={20} fill={cor} fontWeight="600">{item.label}</text>
            <rect x={110} y={22 + i * 56} width={460} height={24} rx={6} fill="white" fillOpacity={0.07} />
            <rect x={110} y={22 + i * 56} width={w} height={24} rx={6} fill={cor} fillOpacity={0.45} />
            <text x={590} y={40 + i * 56} fontSize={16} fill={cor} opacity={0.65}>{item.normal}</text>
          </g>
        );
      })}
    </svg>
  );
};

// --- Slide individual ---
const Slide: React.FC<{ scene: Scene; total: number; index: number }> = ({ scene, total, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fadeIn = interpolate(frame, [0, 15], [0, 1], { extrapolateRight: 'clamp' });
  const titleY = interpolate(frame, [0, 20], [-20, 0], { extrapolateRight: 'clamp' });
  const progPct = Math.round((index + 1) / total * 100);

  const renderVisual = () => {
    switch (scene.tipo) {
      case 'passos':     return <PassosDiagrama cor={scene.corAcc} frame={frame} />;
      case 'comparacao': return <ComparacaoDiagrama cor={scene.corAcc} frame={frame} />;
      case 'formula':    return <FormulaBox cor={scene.corAcc} frame={frame} />;
      case 'exemplo':    return <ExemploBox cor={scene.corAcc} frame={frame} />;
      case 'valores':    return <ValoresBox cor={scene.corAcc} frame={frame} />;
      default:           return <Onda cor={scene.corAcc} />;
    }
  };

  return (
    <AbsoluteFill style={{ background: scene.corFundo, opacity: fadeIn }}>
      {/* Header */}
      <div style={{
        position: 'absolute', top: 0, left: 0, right: 0, height: 64,
        background: 'rgba(255,255,255,0.03)',
        borderBottom: '1px solid rgba(255,255,255,0.08)',
        display: 'flex', alignItems: 'center',
        padding: '0 40px', justifyContent: 'space-between',
      }}>
        <span style={{ fontSize: 14, color: scene.corAcc, letterSpacing: 3, fontWeight: 700, opacity: 0.8 }}>
          CENA {String(index + 1).padStart(2, '0')} / {total}
        </span>
        <span style={{ fontSize: 36 }}>{scene.icone}</span>
      </div>

      {/* Título */}
      <div style={{
        position: 'absolute', top: 80, left: 0, right: 0,
        textAlign: 'center', padding: '0 80px',
        transform: `translateY(${titleY}px)`,
      }}>
        <span style={{
          fontSize: 32, fontWeight: 700, color: scene.corAcc,
          textTransform: 'uppercase', letterSpacing: 1.5, lineHeight: 1.3,
          fontFamily: 'DejaVu Sans, sans-serif',
        }}>
          {scene.titulo}
        </span>
      </div>

      {/* Visual dinâmico */}
      {renderVisual()}

      {/* Palavras-chave */}
      <div style={{
        position: 'absolute', bottom: 50, left: 0, right: 0,
        display: 'flex', justifyContent: 'center', gap: 14, flexWrap: 'wrap', padding: '0 60px',
      }}>
        {scene.palavrasChave.slice(0, 4).map((kw, j) => (
          <span key={j} style={{
            border: `1.5px solid ${scene.corAcc}`, borderRadius: 20,
            padding: '5px 16px', fontSize: 17, fontWeight: 600,
            color: scene.corAcc, background: 'rgba(255,255,255,0.05)',
            fontFamily: 'DejaVu Sans, sans-serif',
          }}>{kw}</span>
        ))}
      </div>

      {/* Barra de progresso */}
      <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, height: 5, background: 'rgba(255,255,255,0.08)' }}>
        <div style={{ height: '100%', width: `${progPct}%`, background: `linear-gradient(90deg, ${scene.corAcc}, #818cf8)` }} />
      </div>
    </AbsoluteFill>
  );
};

// --- Composição principal ---
export const MedVideo: React.FC<Props> = ({ scenes }) => {
  let startFrame = 0;
  return (
    <AbsoluteFill>
      {scenes.map((scene, i) => {
        const from = startFrame;
        startFrame += scene.durFrames;
        return (
          <Sequence key={i} from={from} durationInFrames={scene.durFrames}>
            <Slide scene={scene} total={scenes.length} index={i} />
            {scene.audioSrc && <Audio src={scene.audioSrc} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
