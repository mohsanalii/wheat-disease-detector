const { useState, useEffect } = React;

function Dashboard() {
    const [history, setHistory] = useState([]);

    useEffect(() => {
        fetch('/history')
            .then(response => response.json())
            .then(data => setHistory(data.reverse()))
            .catch(error => console.error('Error fetching history:', error));
    }, []);

    return (
        <div className="p-4 bg-gray-100 rounded-lg shadow-lg">
            <h2 className="text-xl font-bold mb-4">Dashboard</h2>
            {history.length === 0 ? (
                <p>No predictions yet.</p>
            ) : (
                <table className="w-full mt-4 border-collapse border border-gray-300">
                    <thead>
                        <tr className="bg-gray-200">
                            <th className="border p-2">Image</th>
                            <th className="border p-2">Date</th>
                            <th className="border p-2">Result</th>
                        </tr>
                    </thead>
                    <tbody>
                        {history.map((entry, index) => (
                            <tr key={index} className="border">
                                <td className="border p-2"><img src={entry.image} width="50" /></td>
                                <td className="border p-2">{entry.date}</td>
                                <td className="border p-2">{entry.result}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}


const rootElement = document.getElementById("dashboard-root");
if (rootElement) {
    ReactDOM.createRoot(rootElement).render(<Dashboard />);
}
