import React, { useState } from 'react';
import './App.css';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function App() {
  // Mock data for users
  const [users, setUsers] = useState([
    { id: 1, name: 'Emily Johnson', email: 'emilyjohnson@yo...', status: 'pending', joined: '2 hours ago' },
    { id: 2, name: 'Jacob Wright', email: 'jacobwright@vai...', status: 'pending', joined: '3 hours ago' },
    { id: 3, name: 'Sarah Lee', email: 'sarahlee@gmail.c...', status: 'active', joined: '1 day ago' },
    { id: 4, name: 'Michael Brown', email: 'michaelbrown@a...', status: 'active', joined: '2 days ago' },
    { id: 5, name: 'Laura Mitchell', email: 'lauramitchell@yo...', status: 'pending', joined: '5 hours ago' },
  ]);

  // Mock data for companies
  const [companies, setCompanies] = useState([
    { id: 1, name: 'ABC Ltd', industry: 'Advertising', registered: '4 days ago', status: 'pending' },
    { id: 2, name: 'AviaTech Solutions', industry: 'Tech', registered: '7 days ago', status: 'pending' },
    { id: 3, name: 'Horizon Corp', industry: 'Finance', registered: '2 days ago', status: 'pending' },
    { id: 4, name: 'ThunderBolt Games', industry: 'Gaming', registered: '2 days ago', status: 'pending' },
    { id: 5, name: 'Innovatech', industry: 'Software', registered: '2 days ago', status: 'approved' },
  ]);

  // Mock data for reported listings
  const [reportedListings, setReportedListings] = useState([
    { id: 1, jobTitle: 'Content Writer', company: 'XYZ Media', reports: 5 },
    { id: 2, jobTitle: 'Data Analyst', company: 'InsightData', reports: 4 },
    { id: 3, jobTitle: 'Web Developer', company: 'EasyWeb Inc', reports: 3 },
  ]);

  // Mock data for job listings
  const [jobListings, setJobListings] = useState([
    { id: 1, jobTitle: 'UX Designer', company: 'Spotify', posted: '3 hours ago', status: 'pending' },
  ]);

  // Analytics data
  const analyticsData = [
    { day: 'Mon', signups: 120, applications: 450 },
    { day: 'Tue', signups: 85, applications: 380 },
    { day: 'Wed', signups: 210, applications: 520 },
    { day: 'Thu', signups: 180, applications: 490 },
    { day: 'Fri', signups: 150, applications: 420 },
    { day: 'Sat', signups: 90, applications: 360 },
    { day: 'Sun', signups: 130, applications: 410 },
  ];

  // Handle user approval/rejection
  const handleUserAction = (userId, action) => {
    setUsers(users.map(user => 
      user.id === userId ? { ...user, status: action } : user
    ));
    alert(`User ${action === 'active' ? 'approved' : 'rejected'} successfully!`);
  };

  // Handle company approval/rejection
  const handleCompanyAction = (companyId, action) => {
    setCompanies(companies.map(company => 
      company.id === companyId ? { ...company, status: action } : company
    ));
    alert(`Company ${action === 'approved' ? 'approved' : 'rejected'} successfully!`);
  };

  // Handle job approval
  const handleJobAction = (jobId, action) => {
    setJobListings(jobListings.map(job => 
      job.id === jobId ? { ...job, status: action } : job
    ));
    alert(`Job ${action === 'approved' ? 'approved' : 'rejected'} successfully!`);
  };

  // Handle remove reported listing
  const handleRemoveReported = (listingId) => {
    setReportedListings(reportedListings.filter(listing => listing.id !== listingId));
    alert('Reported listing removed!');
  };

  return (
    <div className="app-container">
      {/* Header */}
      <div className="dashboard-header">
        <h1># JobFinder</h1>
        <div className="header-links">
          <span style={{ color: 'white', marginRight: '20px', cursor: 'pointer' }}>Dashboard</span>
          <span style={{ color: 'white', marginRight: '20px', cursor: 'pointer' }}>Users</span>
          <span style={{ color: 'white', marginRight: '20px', cursor: 'pointer' }}>Companies</span>
          <span style={{ color: 'white', marginRight: '20px', cursor: 'pointer' }}>Reports</span>
          <span style={{ color: 'white', cursor: 'pointer' }}>Settings</span>
        </div>
      </div>

      <hr style={{ border: '1px solid rgba(255,255,255,0.2)', margin: '20px 0' }} />

      {/* Welcome Section */}
      <div className="admin-welcome">
        <h2>Welcome back, Admin!</h2>
        <p>Admin, welcome to our Admin!</p>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>4,532</h3>
          <p>Total Users</p>
        </div>
        <div className="stat-card">
          <h3>1,268</h3>
          <p>Total Companies</p>
        </div>
        <div className="stat-card">
          <h3>287</h3>
          <p>Pending Approvals</p>
        </div>
        <div className="stat-card">
          <h3>345</h3>
          <p>Reported Listings</p>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="dashboard-content">
        {/* Left Column */}
        <div className="main-content">
          {/* Users Table */}
          <div className="section">
            <h3>Users</h3>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map(user => (
                    <tr key={user.id}>
                      <td style={{ fontWeight: '500' }}>{user.name}</td>
                      <td>{user.email}</td>
                      <td>
                        <span className={`status-badge status-${user.status}`}>
                          {user.status === 'active' ? 'Active' : 'Pending'}
                        </span>
                      </td>
                      <td>
                        <div className="button-group">
                          {user.status === 'pending' && (
                            <>
                              <button 
                                className="btn btn-approve"
                                onClick={() => handleUserAction(user.id, 'active')}
                              >
                                Approve
                              </button>
                              <button 
                                className="btn btn-reject"
                                onClick={() => handleUserAction(user.id, 'rejected')}
                              >
                                Reject
                              </button>
                            </>
                          )}
                          <button className="btn btn-view">View</button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Companies Table */}
          <div className="section">
            <h3>Companies</h3>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Company</th>
                    <th>Industry</th>
                    <th>Registered</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {companies.map(company => (
                    <tr key={company.id}>
                      <td style={{ fontWeight: '500' }}>{company.name}</td>
                      <td>{company.industry}</td>
                      <td>{company.registered}</td>
                      <td>
                        <span className={`status-badge status-${company.status}`}>
                          {company.status === 'approved' ? 'Approved' : 'Pending'}
                        </span>
                      </td>
                      <td>
                        <div className="button-group">
                          {company.status === 'pending' && (
                            <>
                              <button 
                                className="btn btn-approve"
                                onClick={() => handleCompanyAction(company.id, 'approved')}
                              >
                                Approve
                              </button>
                              <button 
                                className="btn btn-reject"
                                onClick={() => handleCompanyAction(company.id, 'rejected')}
                              >
                                Reject
                              </button>
                            </>
                          )}
                          <button className="btn btn-view">View</button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Right Column */}
        <div className="sidebar">
          {/* Analytics Chart */}
          <div className="section">
            <h3>Site Analytics</h3>
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={analyticsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="day" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="signups" 
                    stroke="#3b82f6" 
                    strokeWidth={2}
                    dot={{ r: 4 }}
                    name="Signups"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="applications" 
                    stroke="#10b981" 
                    strokeWidth={2}
                    dot={{ r: 4 }}
                    name="Applications"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Reported Listings */}
          <div className="section">
            <h3>Reported Listings</h3>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Reports</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {reportedListings.map(listing => (
                    <tr key={listing.id}>
                      <td style={{ fontWeight: '500' }}>{listing.jobTitle}</td>
                      <td>{listing.company}</td>
                      <td>
                        <span className="status-badge status-reported">
                          {listing.reports} Reports
                        </span>
                      </td>
                      <td>
                        <div className="button-group">
                          <button 
                            className="btn btn-approve"
                            onClick={() => alert('Marked as reviewed')}
                          >
                            Review
                          </button>
                          <button 
                            className="btn btn-reject"
                            onClick={() => handleRemoveReported(listing.id)}
                          >
                            Remove
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Latest Job Listings */}
          <div className="section">
            <h3>Latest Job Listings</h3>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Posted</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {jobListings.map(job => (
                    <tr key={job.id}>
                      <td style={{ fontWeight: '500' }}>{job.jobTitle}</td>
                      <td>{job.company}</td>
                      <td>{job.posted}</td>
                      <td>
                        <div className="button-group">
                          <button 
                            className="btn btn-approve"
                            onClick={() => handleJobAction(job.id, 'approved')}
                          >
                            Approve
                          </button>
                          <button 
                            className="btn btn-reject"
                            onClick={() => handleJobAction(job.id, 'rejected')}
                          >
                            Reject
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;