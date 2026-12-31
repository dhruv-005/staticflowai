import React from "react";

export const DocumentationPage = () => {
  return (
    <div className="py-8">
      <h2 className="text-xl font-semibold text-[#F5F5F5]">Documentation</h2>
      <p className="text-[#71717A] mb-4">
        Getting started with StaticFlowAI
      </p>
      <ul className="text-[#71717A] space-y-2">
        <li>
          <span className="text-[#E53935]">Getting started</span>
          <span className="ml-2 text-[#71717A]">Quick start guide</li>
        </li>
        <li>
          <span className="text-[#E53935]">API reference</span>
          <span className="ml-2 text-[#71717A]">Complete endpoint documentation</li>
        </li>
        <li>
          <span className="text-[#E53935]">Authentication</span>
          <span className="ml-2 text-[#71717A]">Auth flow guide</li>
        </li>
      </ul>
    </div>
  );
};
