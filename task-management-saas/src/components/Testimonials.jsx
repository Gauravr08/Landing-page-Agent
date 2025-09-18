import React from 'react';

export default function Testimonials() {
  const testimonials = [
    {
      name: "Sarah Lin",
      role: "Product Lead, NexGen",
      quote: "TaskFlow cut our sprint planning time in half. The automation alone is worth the switch."
    },
    {
      name: "Marcus Torres",
      role: "Founder, RemoteFirst",
      quote: "Finally, a tool that understands remote teams. Our productivity has never been this consistent."
    },
    {
      name: "Aisha Patel",
      role: "Operations Manager, BloomCo",
      quote: "The UI is clean, the features are deep, and the support is lightning-fast. Highly recommend."
    }
  ];

  return (
    <section aria-label="Testimonials" className="py-20 px-6 md:px-12 lg:px-24 bg-gray-100">
      <div className="max-w-6xl mx-auto">
        <h2 className="text-3xl md:text-4xl font-bold text-center text-gray-900 mb-16">Trusted by Thousands of Teams</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {testimonials.map((testimonial, index) => (
            <div key={index} className="bg-white p-8 rounded-xl shadow-md hover:shadow-xl transition duration-300">
              <blockquote className="text-lg text-gray-700 mb-6 italic">“{testimonial.quote}”</blockquote>
              <div>
                <p className="font-semibold text-gray-900">{testimonial.name}</p>
                <p className="text-gray-600 text-sm">{testimonial.role}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}