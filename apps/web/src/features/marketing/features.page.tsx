import React from "react";

export const FeaturesPage = () => {
  return (
    <div className="py-8">
      <h2 className="text-xl font-semibold text-[#F5F5F5]">Features</h2>
      <ul className="text-[#71717A] space-y-4">
        <li>
          <span className="text-[#E53935]">Natural language to API generation</span>
          <span className="ml-2 text-[#71717A]">Describe your API in plain English</li>
        </li>
        <li>
          <span className="text-[#E53935]">Automatic code generation</span>
          <span className="ml-2 text-[#71717A]">Generate complete API implementations</li>
        </li>
        <li>
          <span className="text-[#E53935]">Authentication and RBAC</span>
          <span className="ml-2 text-[#71717A]">Built-in authentication and authorization</li>
        </li>
        <li>
          <span className="text-[#E53935]">Project management</span>
          <span className="ml-2 text-[#71717A]">Manage projects and organizations</li>
        </li>
        <li>
          <span className="text-[#E53935]">Code generation</span>
          <span className="ml-2 text-[#71717A]">Generate configuration, main.py, README</li>
        </li>
      </ul>
    </div>
  );
};
