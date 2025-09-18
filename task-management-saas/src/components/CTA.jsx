import React from 'react';

export default function CTA() {
  return (
    <section aria-label="Call to Action" className="py-20 px-6 md:px-12 lg:px-24 bg-gradient-to-r from-indigo-700 to-purple-700 text-white text-center">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-3xl md:text-4xl font-bold mb-6">Ready to Transform Your Workflow?</h2>
        <p className="text-lg mb-8 opacity-90">Join over 50,000 users who trust TaskFlow to manage their day, every day.</p>
        <a href="#" className="bg-yellow-400 hover:bg-yellow-500 text-gray-900 font-bold py-4 px-8 rounded-lg inline-block shadow-lg transition duration-300">
          Get Started — Free Forever Plan
        </a>
      </div>
    </section>
  );
}