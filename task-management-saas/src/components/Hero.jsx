import React from 'react';

export default function Hero() {
  return (
    <section aria-label="Hero" className="bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500 text-white py-20 px-6 md:px-12 lg:px-24">
      <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center">
        <div className="md:w-1/2 mb-10 md:mb-0">
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold leading-tight mb-6">
            Organize Work. <span className="text-yellow-300">Flow Better.</span>
          </h1>
          <p className="text-lg md:text-xl mb-8 opacity-90">
            TaskFlow empowers teams and individuals to manage tasks intelligently — with collaboration, automation, and clarity.
          </p>
          <div className="flex flex-col sm:flex-row gap-4">
            <a href="#" className="bg-yellow-400 hover:bg-yellow-500 text-gray-900 font-semibold py-3 px-8 rounded-lg transition duration-300 shadow-md">
              Start Free Trial
            </a>
            <a href="#features" className="border border-white text-white font-medium py-3 px-8 rounded-lg hover:bg-white hover:bg-opacity-10 transition duration-300">
              See Features
            </a>
          </div>
        </div>
        <div className="md:w-1/2 flex justify-center">
          <img src="/hero-dashboard.png" alt="TaskFlow Dashboard Preview" className="max-w-full h-auto rounded-xl shadow-2xl border-4 border-white" />
        </div>
      </div>
    </section>
  );
}