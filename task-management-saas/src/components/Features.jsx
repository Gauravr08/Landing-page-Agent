import React from 'react';

export default function Features() {
  const features = [
    {
      title: "Smart Prioritization",
      description: "AI-powered task ranking helps you focus on what matters most — automatically."
    },
    {
      title: "Real-Time Collaboration",
      description: "Assign, comment, and track progress with your team — live, in sync."
    },
    {
      title: "Intuitive Dashboards",
      description: "Visual boards, timelines, and analytics — all designed for clarity and action."
    }
  ];

  return (
    <section id="features" aria-label="Features" className="py-20 px-6 md:px-12 lg:px-24 bg-white">
      <div className="max-w-6xl mx-auto">
        <h2 className="text-3xl md:text-4xl font-bold text-center text-gray-900 mb-16">Why Teams Choose TaskFlow</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
          {features.map((feature, index) => (
            <div key={index} className="bg-gray-50 p-8 rounded-xl shadow-md hover:shadow-lg transition duration-300 transform hover:-translate-y-1">
              <h3 className="text-xl font-semibold text-gray-800 mb-4">{feature.title}</h3>
              <p className="text-gray-600">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}