import {useEffect, useState} from "react";

interface Actividad{
  fecha: string;
  usuario: string;
  equipo: string;
  app: string;
  titulo: string;
  inactivo: string;
}

function App() {
  const [filas, setFilas] = useState<Record<string, Actividad>>({});

  useEffect(()=>{
    const ws = new WebSocket("ws://localhost:8000/ws");

    ws.onmessage = (e) => {
    const d: Actividad = JSON.parse(e.data);
    // Una fila por usuario y equipo: si ya existe solo se reemplaza su fila
    setFilas((prev)=> ({...prev, [`${d.usuario}-${d.equipo}`]: d}));
  };

  return () => ws.close();
  }, [])

  return (
    <>
    <div className="overflow-x-auto rounded-lg border border-gray-200">
      <table className="w-full text-sm text-left">
        <thead  className="bg-gray-100 text-gray-700 uppercase">
          <tr>
            <td className="px-6 py-3">Nombre de usuario</td>
            <td className="px-6 py-3">Aplicación</td>
            <td className="px-6 py-3">Titulo</td>
            <td className="px-6 py-3">Actividad</td>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">

          {Object.entries(filas).map(([id, f])=>(
            <tr key={id} className="bg-white hover:bg-gray-50 transition-colors">
              {/* Esto e sun ejemplo */}
              <td className="px-6 py-4">{f.usuario}</td>
              <td className="px-6 py-4">{f.app}</td>
              <td className="px-6 py-4">{f.titulo}</td>
              <td className="px-6 py-4">{f.inactivo? "Inactivo":"Activo"}</td>
            </tr>
          ))}
          
        </tbody>
      </table>
    </div>
    </>
  )
}

export default App
