import React from "react";

export const LandingPage = () => {
  return (
    <div className="min-h-screen bg-background py-8 px-4 md:px-8">
      <div className="max-w-2xl mx-auto text-center">
        <h1 className="text-4xl font-bold text-[#F5F5F5] mb-4">
          AI-Powered API Engineering
        </h1>
        <p className="text-[#71717A] text-lg mb-8">
          Generate complete API implementations from natural language prompts.
        </p>
        
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 mt-8">
          <div>
            <h3 className="text-lg font-bold text-[#F5F5F5]">Features</h3>
            <ul className="text-[#71717A] space-y-2">
              <li>Natural language to API</li>
              <li>Code generation</li>
              <li>Authentication</li>
              <li>Project management</li>
            </ul>
          </div>
          <div>
            <h3 className="text-lg font-bold text-[#F5F5F5]">Resources</h3>
            <ul className="text-[#71717A] space-y-2">
              <li>Documentation</li>
              <li>API reference</li>
              <li>Getting started</li>
            </ul>
          </div>
          <div>
            <h3 className="text-lg font-bold text-[#F5F5F5]">Company</h3>
            <ul className="text-[#71717A] space-y-2">
              <li>About</li>
              <li>Contact</li>
              <li>Careers</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};
