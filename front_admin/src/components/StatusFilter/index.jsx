import React from 'react';
import './StatusFilter.css';

const StatusFilter = ({ value, onChange, disabled = false }) => {
  return (
    <div className="status-filter">
      <label htmlFor="status-filter" className="filter-label">
        Filter by status:
      </label>
      <select
        id="status-filter"
        value={value}
        onChange={onChange}
        disabled={disabled}
        className="filter-select"
      >
        <option value="active">Active</option>
        <option value="inactive">Inactive</option>
        <option value="all">All</option>
      </select>
    </div>
  );
};

export default StatusFilter; 