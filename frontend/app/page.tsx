"use client";

import React, { useState, useEffect } from "react";
import {
    BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
    PieChart, Pie, Cell
} from "recharts";
import {
    Activity, TrendingUp, Users, MessageSquare, ThumbsUp, ThumbsDown, Radio
} from "lucide-react";

const API_URL = "http://localhost:8000";
const WS_URL = "ws://localhost:8000/ws";
const COLORS = ['#10b981', '#ef4444'];

export default function Dashboard() {
    const [data, setData] = useState<any[]>([]);
    const [recentFeedback, setRecentFeedback] = useState<any[]>([]);
    const [ws, setWs] = useState<WebSocket | null>(null);
    const [stats, setStats] = useState({
        totalInteractions: 0,
        positiveRate: 0,
        averageScore: 0,
        activeUsers: 0
    });

    useEffect(() => {
        fetchStats();
        const websocket = new WebSocket(WS_URL);

        websocket.onopen = () => console.log("WebSocket connected");

        websocket.onmessage = (event) => {
            const message = JSON.parse(event.data);
            if (message.type === "initial_stats" || message.type === "new_feedback") {
                fetchStats();
            }
        };

        setWs(websocket);
        return () => websocket.close();
    }, []);

    const fetchStats = async () => {
        try {
            const response = await fetch(`${API_URL}/stats`);
            const result = await response.json();
            if (result.stats.personas?.length > 0) {
                setData(result.stats.personas);

                const total = result.stats.personas.reduce((acc: number, p: any) => acc + p.positive + p.negative, 0);
                const positive = result.stats.personas.reduce((acc: number, p: any) => acc + p.positive, 0);
                const uniqueUsers = result.stats.personas.length;

                setStats({
                    totalInteractions: total,
                    positiveRate: total > 0 ? Math.round((positive / total) * 100) : 0,
                    averageScore: total > 0 ? positive / total : 0,
                    activeUsers: uniqueUsers
                });
            }

            setRecentFeedback(result.recent || []);
        } catch (error) {
            console.error("Failed to fetch stats:", error);
        }
    };

    const pieData = data.length > 0 ? [
        { name: 'Positive', value: data.reduce((acc, p) => acc + p.positive, 0) },
        { name: 'Negative', value: data.reduce((acc, p) => acc + p.negative, 0) }
    ] : [];

    return (
        <div className="min-h-screen bg-[#f2f2f7] flex flex-col items-center relative">

            {/* Navigation */}
            <nav className="w-full backdrop-blur-sm bg-white/50 border-b border-gray-200 z-10">
                <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
                    <div className="text-2xl font-extrabold text-orange-500">GQICS</div>
                    <div className="hidden md:flex items-center gap-6">
                        {['Features', 'Analytics', 'About'].map(link => (
                            <a
                                key={link}
                                href="#"
                                className="text-gray-600 hover:text-orange-500 transition-colors font-medium"
                            >
                                {link}
                            </a>
                        ))}
                        <button className="px-6 py-2 bg-gradient-to-r from-orange-500 to-orange-400 text-white rounded-full shadow-md hover:shadow-lg transition">
                            Get Started
                        </button>
                    </div>
                </div>
            </nav>

            {/* Hero */}
            <section className="relative z-10 text-center py-16 px-6 w-full">
                <h1 className="text-7xl md:text-8xl font-extrabold text-orange-500 mb-4 tracking-wider">
                    GQICS
                </h1>
                <p className="text-xl text-gray-600 mb-2">
                    <span className="text-orange-500">G</span>eneral{" "}
                    <span className="text-orange-500">Q</span>uantum{" "}
                    <span className="text-orange-500">I</span>mplementing{" "}
                    <span className="text-orange-500">C</span>ontinuum{" "}
                    <span className="text-orange-500">S</span>ystem
                </p>
                <p className="text-gray-500 text-sm mb-8">FeedbackTune - Advanced Agentic Learning Framework</p>

                <div className="flex justify-center">
                    <div className={`px-4 py-2 flex items-center gap-2 rounded-full text-sm font-medium transition ${ws?.readyState === 1
                        ? "bg-green-100 text-green-700 animate-pulse"
                        : "bg-red-100 text-red-700"
                        }`}>
                        <Radio size={14} />
                        {ws?.readyState === 1 ? 'Live' : 'Offline'}
                    </div>
                </div>
            </section>

            {/* Stats */}
            <section className="w-full max-w-6xl px-6 mb-16 grid grid-cols-2 md:grid-cols-4 gap-6">
                <StatBox label="Interactions" value={stats.totalInteractions.toLocaleString()} icon={<Activity size={20} />} />
                <StatBox label="Positive Rate" value={`${stats.positiveRate}%`} icon={<TrendingUp size={20} />} />
                <StatBox label="Active Users" value={stats.activeUsers.toLocaleString()} icon={<Users size={20} />} />
                <StatBox label="Avg Score" value={`${(stats.averageScore * 100).toFixed(0)}%`} icon={<MessageSquare size={20} />} />
            </section>

            {/* Charts */}
            <section className="w-full max-w-6xl px-6 grid lg:grid-cols-2 gap-8 mb-16">
                {/* Bar Chart */}
                <Card title="Feedback Distribution">
                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={data.length > 0 ? data : [{ name: "No data", positive: 0, negative: 0 }]}>
                            <XAxis dataKey="name" stroke="#9ca3af" fontSize={12} />
                            <YAxis stroke="#9ca3af" fontSize={12} />
                            <Tooltip
                                contentStyle={{ backgroundColor: '#fff', borderRadius: 12, borderColor: '#ddd' }}
                                itemStyle={{ color: '#f97316' }}
                            />
                            <Bar dataKey="positive" fill="#10b981" radius={[8, 8, 0, 0]} />
                            <Bar dataKey="negative" fill="#ef4444" radius={[8, 8, 0, 0]} />
                        </BarChart>
                    </ResponsiveContainer>
                </Card>

                {/* Pie Chart */}
                <Card title="Sentiment Analysis">
                    <ResponsiveContainer width="100%" height={280}>
                        <PieChart>
                            <Pie
                                data={pieData.length > 0 ? pieData : [{ name: "No data", value: 1 }]}
                                cx="50%" cy="50%"
                                innerRadius={60} outerRadius={100}
                                paddingAngle={6} dataKey="value"
                            >
                                {pieData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                ))}
                            </Pie>
                            <Tooltip contentStyle={{ backgroundColor: '#fff', borderRadius: 12, borderColor: '#ddd' }} />
                        </PieChart>
                    </ResponsiveContainer>
                </Card>
            </section>

            {/* Live Feedback */}
            <section className="w-full max-w-6xl px-6 mb-16">
                <Card title="Live Feedback Stream">
                    <div className="space-y-3">
                        {recentFeedback.length > 0 ? recentFeedback.slice(0, 5).map((fb, i) => (
                            <div key={i} className="bg-white/30 backdrop-blur-sm rounded-xl p-4 flex flex-col gap-1 hover:shadow-lg transition-shadow">
                                <div className="flex justify-between items-center">
                                    <span className="text-orange-500 font-semibold text-sm">{fb.user_id}</span>
                                    <span className="text-gray-500 text-xs">{new Date(fb.created_at).toLocaleString()}</span>
                                    {fb.score !== null && (
                                        <div className="flex items-center gap-1 px-2 py-1 rounded-full bg-white/30 border border-gray-200">
                                            {fb.score >= 0.5 ? <ThumbsUp size={12} className="text-green-500" /> : <ThumbsDown size={12} className="text-red-500" />}
                                            <span className="text-gray-700 text-xs font-medium">{(fb.score * 100).toFixed(0)}%</span>
                                        </div>
                                    )}
                                </div>
                                {fb.comments && <p className="text-gray-600 text-sm">{fb.comments}</p>}
                            </div>
                        )) : (
                            <div className="text-center py-12 text-gray-400">
                                <MessageSquare size={48} className="mx-auto mb-4 opacity-50" />
                                <p>No feedback data yet</p>
                                <p className="text-sm mt-2">Integrate SDK to start collecting</p>
                            </div>
                        )}
                    </div>
                </Card>
            </section>
        </div>
    );
}

// --- StatBox ---
function StatBox({ label, value, icon }: any) {
    return (
        <div className="bg-white/30 backdrop-blur-sm rounded-2xl p-6 flex flex-col items-start gap-3 shadow-md hover:shadow-lg transition-shadow">
            <div className="p-2 rounded-lg bg-white/20">{icon}</div>
            <div className="text-3xl font-bold text-gray-800">{value}</div>
            <div className="text-xs uppercase text-gray-500 font-medium">{label}</div>
        </div>
    );
}

// --- Card ---
function Card({ title, children }: any) {
    return (
        <div className="bg-white/30 backdrop-blur-sm rounded-2xl p-6 shadow-md hover:shadow-lg transition-shadow">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">{title}</h3>
            {children}
        </div>
    );
}
