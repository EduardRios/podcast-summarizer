import { useState } from 'react';
import InputForm from './components/InputForm';
import { ClipLoader } from 'react-spinners';

function App() {
  const [loading, setLoading] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);

  const handleProcess = async (url) => {
    setLoading(true);
    setAudioUrl(null);

    // TODO: aquí se hará la llamada real al backend
    // Simulación con timeout:
    setTimeout(() => {
      setLoading(false);
      // audio de prueba; más tarde vendrá del backend
      setAudioUrl('https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3');
    }, 3000);
  };

  return (
    <div style={{
      maxWidth: 600,
      margin: '50px auto',
      padding: '0 20px',
      textAlign: 'center',
      justifyContent: 'center',
      alignItems:'center'
    }}>
      <h1>Podcast Summarizer</h1>

      <InputForm onSubmit={handleProcess} />

      {loading && (
        <div style={{ marginTop: '24px' }}>
          <ClipLoader size={40} color="#3182ce" />
          <p>Processing...</p>
        </div>
      )}

      {audioUrl && !loading && (
        <div style={{ marginTop: '24px' }}>
          <audio controls src={audioUrl} style={{ width: '100%' }}>
            Your browser does not support the audio element.
          </audio>
        </div>
      )}
    </div>
  );
}

export default App;