import React from 'react';

const Hero = () => {
  return (
    <section className="bg-gradient-to-br from-indigo-50 to-white py-16 md:py-24 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center gap-12">
        {/* Text Content */}
        <div className="md:w-1/2 space-y-6">
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-gray-900 leading-tight">
            AI-Powered Notes for <span className="text-indigo-600">Smarter</span> Studying
          </h1>
          <p className="text-lg sm:text-xl text-gray-600 leading-relaxed">
            Transform your lecture recordings and textbooks into intelligent, searchable summaries. Notebook LLM helps students learn faster and retain more.
          </p>
          <div className="pt-4">
            <button className="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-3 px-8 rounded-lg shadow-md transition duration-300 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-opacity-50">
              Start Your Free Trial
            </button>
          </div>
        </div>

        {/* Illustrative Graphic Placeholder */}
        <div className="md:w-1/2 relative">
          <div className="bg-gradient-to-tr from-indigo-100 to-purple-100 rounded-2xl p-6 shadow-xl transform rotate-3 hover:rotate-0 transition-transform duration-500">
            <img 
              src="https://via.placeholder.com/600x400/4F46E5/FFFFFF?text=AI+Notebook+Visual" 
              alt="AI-powered notebook transforming lecture audio into structured notes" 
              className="w-full h-auto rounded-lg shadow-lg"
            />
          </div>
        </div>
      </div>
    </section>
  );
};

export default Hero;