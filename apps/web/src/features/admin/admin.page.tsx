import React from "react";
import { Card } from "../dashboard/dashboard-card";

export const AdminPage = () => {
  return (
    <div className="py-8">
      <h2 className="text-xl font-semibold text-[#F5F5F5]">Administration</h2>
      <Card title="User Management" />
      <Card title="Organization Settings" />
      <Card title="API Key Management" />
      <Card title="Provider Configuration" />
      <Card title="Usage Information" />
    </div>
  );
};
