import React from 'react';

export default function Footer() {
  return (
    <footer aria-label="Site Footer" className="bg-gray-900 text-gray-400 py-12 px-6 md:px-12 lg:px-24">
      <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-10">
        <div>
          <h3 className="text-white font-bold text-lg mb-4">TaskFlow</h3>
          <p className="text-sm">Smarter task management for modern teams and solo creators.</p>
        </div>
        <div>
          <h4 className="text-white font-medium mb-4">Product</h4>
          <ul className="text-sm space-y-2">
            <li><a href="#" className="hover:text-white transition">Features</a></li>
            <li><a href="#" className="hover:text-white transition">Pricing</a></li>
            <li><a href="#" className="hover:text-white transition">Integrations</a></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-medium mb-4">Company</h4>
          <ul className="text-sm space-y-2">
            <li><a href="#" className="hover:text-white transition">About</a></li>
            <li><a href="#" className="hover:text-white transition">Careers</a></li>
            <li><a href="#" className="hover:text-white transition">Blog</a></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-medium mb-4">Support</h4>
          <ul className="text-sm space-y-2">
            <li><a href="#" className="hover:text-white transition">Help Center</a></li>
            <li><a href="#" className="hover:text-white transition">Contact Us</a></li>
            <li><a href="#" className="hover:text-white transition">Status</a></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-gray-800 mt-10 pt-8 text-center text-sm">
        <p>&copy; {new Date().getFullYear()} TaskFlow, Inc. All rights reserved.</p>
      </div>
    </footer>
  );
}