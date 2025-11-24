import React, { useState } from 'react';
import { FileText, DollarSign, Calendar, Tag, Building2, Send } from 'lucide-react';
import axios from 'axios';

const ResultDisplay = ({ result }) => {
    const [isSending, setIsSending] = useState(false);
    const [ghlStatus, setGhlStatus] = useState(null);
    const [showContactForm, setShowContactForm] = useState(false);
    const [contactInfo, setContactInfo] = useState({
        name: '',
        email: '',
        phone: ''
    });

    if (!result) return null;

    const { data, status, storage_location } = result;

    const handleOpenContactForm = () => {
        // Pre-fill with vendor name if available
        setContactInfo({
            name: data.vendor || '',
            email: '',
            phone: ''
        });
        setShowContactForm(true);
    };

    const handleSendToGHL = async () => {
        setIsSending(true);
        setGhlStatus(null);
        setShowContactForm(false);

        try {
            const payload = {
                ...data,
                contact_name: contactInfo.name,
                contact_email: contactInfo.email,
                contact_phone: contactInfo.phone
            };
            const response = await axios.post('http://localhost:8000/send-to-ghl', payload);
            // Check the success field in the response
            if (response.data.success) {
                setGhlStatus({ success: true, message: response.data.message });
            } else {
                setGhlStatus({ success: false, message: response.data.message || response.data.error });
            }
        } catch (error) {
            setGhlStatus({ success: false, message: error.response?.data?.detail || 'Failed to send to GHL' });
        } finally {
            setIsSending(false);
        }
    };

    return (
        <div className="w-full max-w-4xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                {/* Header */}
                <div className="bg-gray-50 px-6 py-4 border-b border-gray-200 flex justify-between items-center">
                    <div className="flex items-center space-x-2">
                        <div className="bg-green-100 p-1.5 rounded-md">
                            <FileText className="w-5 h-5 text-green-700" />
                        </div>
                        <h2 className="text-lg font-semibold text-gray-900">Extraction Results</h2>
                    </div>
                    <div className="flex items-center space-x-3">
                        <span className="px-3 py-1 bg-green-100 text-green-800 text-xs font-medium rounded-full uppercase tracking-wide">
                            {status}
                        </span>
                        <button
                            onClick={handleOpenContactForm}
                            disabled={isSending}
                            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                        >
                            <Send className="w-4 h-4" />
                            <span>{isSending ? 'Sending...' : 'Send to GHL'}</span>
                        </button>
                    </div>
                </div>

                {/* Contact Form Modal */}
                {showContactForm && (
                    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                        <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
                            <h3 className="text-lg font-semibold text-gray-900 mb-4">Contact Information</h3>
                            <p className="text-sm text-gray-600 mb-4">
                                Specify the contact details for this invoice in GoHighLevel:
                            </p>

                            <div className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">
                                        Contact Name *
                                    </label>
                                    <input
                                        type="text"
                                        value={contactInfo.name}
                                        onChange={(e) => setContactInfo({ ...contactInfo, name: e.target.value })}
                                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        placeholder="e.g., John Smith"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">
                                        Email *
                                    </label>
                                    <input
                                        type="email"
                                        value={contactInfo.email}
                                        onChange={(e) => setContactInfo({ ...contactInfo, email: e.target.value })}
                                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        placeholder="john@example.com"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">
                                        Phone (optional)
                                    </label>
                                    <input
                                        type="tel"
                                        value={contactInfo.phone}
                                        onChange={(e) => setContactInfo({ ...contactInfo, phone: e.target.value })}
                                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        placeholder="+1 (555) 123-4567"
                                    />
                                </div>
                            </div>

                            <div className="flex space-x-3 mt-6">
                                <button
                                    onClick={() => setShowContactForm(false)}
                                    className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50"
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleSendToGHL}
                                    disabled={!contactInfo.name || !contactInfo.email}
                                    className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                                >
                                    Send to GHL
                                </button>
                            </div>
                        </div>
                    </div>
                )}

                {/* GHL Status Message */}
                {ghlStatus && (
                    <div className={`mx-6 mt-4 p-4 rounded-lg ${ghlStatus.success ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
                        {ghlStatus.message}
                    </div>
                )}

                <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-8">
                    {/* Left Column: Key Fields */}
                    <div className="space-y-6">
                        <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-4">Extracted Data</h3>

                        <div className="space-y-4">
                            <div className="flex items-start space-x-3">
                                <Building2 className="w-5 h-5 text-gray-400 mt-0.5" />
                                <div>
                                    <p className="text-sm text-gray-500">Vendor</p>
                                    <p className="text-lg font-medium text-gray-900">{data.vendor || "—"}</p>
                                </div>
                            </div>

                            <div className="flex items-start space-x-3">
                                <DollarSign className="w-5 h-5 text-gray-400 mt-0.5" />
                                <div>
                                    <p className="text-sm text-gray-500">Amount</p>
                                    <p className="text-2xl font-bold text-gray-900">
                                        {data.amount ? `$${data.amount.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "—"}
                                    </p>
                                </div>
                            </div>

                            <div className="flex items-start space-x-3">
                                <Calendar className="w-5 h-5 text-gray-400 mt-0.5" />
                                <div>
                                    <p className="text-sm text-gray-500">Date</p>
                                    <p className="text-base font-medium text-gray-900">{data.date || "—"}</p>
                                </div>
                            </div>

                            <div className="flex items-start space-x-3">
                                <Tag className="w-5 h-5 text-gray-400 mt-0.5" />
                                <div>
                                    <p className="text-sm text-gray-500">Cost Code Guess</p>
                                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                                        {data.cost_code_guess || "Unknown"}
                                    </span>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Right Column: Line Items & JSON Preview */}
                    <div>
                        {/* Line Items Table */}
                        {data.line_items && data.line_items.length > 0 && (
                            <div className="mb-8">
                                <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-3">Line Items</h3>
                                <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 rounded-lg">
                                    <table className="min-w-full divide-y divide-gray-300">
                                        <thead className="bg-gray-50">
                                            <tr>
                                                <th scope="col" className="py-2 pl-4 pr-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Parent Item</th>
                                                <th scope="col" className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Description</th>
                                                <th scope="col" className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Material</th>
                                                <th scope="col" className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Labor</th>
                                                <th scope="col" className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Equip</th>
                                                <th scope="col" className="px-3 py-2 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Total</th>
                                            </tr>
                                        </thead>
                                        <tbody className="divide-y divide-gray-200 bg-white">
                                            {data.line_items.map((item, idx) => (
                                                <tr key={idx}>
                                                    <td className="whitespace-nowrap py-2 pl-4 pr-3 text-xs text-gray-500">{item.parent_item || "—"}</td>
                                                    <td className="whitespace-nowrap px-3 py-2 text-sm text-gray-900">{item.description}</td>
                                                    <td className="whitespace-nowrap px-3 py-2 text-sm text-gray-500 text-right">
                                                        {item.material_cost ? item.material_cost.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '—'}
                                                    </td>
                                                    <td className="whitespace-nowrap px-3 py-2 text-sm text-gray-500 text-right">
                                                        {item.labor_cost ? item.labor_cost.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '—'}
                                                    </td>
                                                    <td className="whitespace-nowrap px-3 py-2 text-sm text-gray-500 text-right">
                                                        {item.equipment_cost ? item.equipment_cost.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '—'}
                                                    </td>
                                                    <td className="whitespace-nowrap px-3 py-2 text-sm font-medium text-gray-900 text-right">
                                                        {item.total ? item.total.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : ''}
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        )}

                        <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-4">Raw JSON Output</h3>
                        <div className="bg-gray-900 rounded-lg p-4 overflow-x-auto">
                            <pre className="text-xs text-green-400 font-mono">
                                {JSON.stringify(data, null, 2)}
                            </pre>
                        </div>
                        <div className="mt-4 text-xs text-gray-400 truncate">
                            Storage: {storage_location}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ResultDisplay;
