import { useState, useEffect, useContext } from 'react';
import { useApi } from '../hooks/useApi';
import { AuthContext } from '../context/AuthContext';
import Card from '../components/Card';
import { Plus, Edit, Trash2, Save, X, Lock } from 'lucide-react';
import axios from 'axios';

const Users = () => {
  const { user: currentUser } = useContext(AuthContext);
  const { data: usersData, loading } = useApi('/users', { interval: 10000 });
  const [users, setUsers] = useState([]);
  const [editingUser, setEditingUser] = useState(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    role: 'analyst',
    email: '',
  });
  const [passwordForm, setPasswordForm] = useState({ newPassword: '', confirmPassword: '' });
  const [changingPassword, setChangingPassword] = useState(null);

  useEffect(() => {
    if (usersData) {
      setUsers(usersData);
    }
  }, [usersData]);

  const handleAddUser = async () => {
    try {
      if (!formData.username || !formData.password) {
        alert('Username and password are required');
        return;
      }
      await axios.post('http://localhost:8000/api/users/create', formData);
      // Refresh users
      const response = await axios.get('http://localhost:8000/api/users');
      setUsers(response.data);
      setShowAddModal(false);
      setFormData({ username: '', password: '', role: 'analyst', email: '' });
    } catch (error) {
      console.error('Error adding user:', error);
      alert(error.response?.data?.detail || 'Failed to add user');
    }
  };

  const handleUpdateUser = async (userId) => {
    try {
      const updateData = {};
      if (formData.username) updateData.username = formData.username;
      if (formData.role) updateData.role = formData.role;
      if (formData.email !== undefined) updateData.email = formData.email;

      await axios.put(`http://localhost:8000/api/users/${userId}`, updateData);
      // Refresh users
      const response = await axios.get('http://localhost:8000/api/users');
      setUsers(response.data);
      setEditingUser(null);
      setFormData({ username: '', password: '', role: 'analyst', email: '' });
    } catch (error) {
      console.error('Error updating user:', error);
      alert(error.response?.data?.detail || 'Failed to update user');
    }
  };

  const handleDeleteUser = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user?')) {
      return;
    }
    try {
      await axios.delete(`http://localhost:8000/api/users/${userId}`);
      // Refresh users
      const response = await axios.get('http://localhost:8000/api/users');
      setUsers(response.data);
    } catch (error) {
      console.error('Error deleting user:', error);
      alert(error.response?.data?.detail || 'Failed to delete user');
    }
  };

  const handleChangePassword = async (userId) => {
    if (passwordForm.newPassword !== passwordForm.confirmPassword) {
      alert('Passwords do not match');
      return;
    }
    if (passwordForm.newPassword.length < 4) {
      alert('Password must be at least 4 characters');
      return;
    }
    try {
      await axios.put(`http://localhost:8000/api/users/${userId}/password`, {
        new_password: passwordForm.newPassword
      });
      setChangingPassword(null);
      setPasswordForm({ newPassword: '', confirmPassword: '' });
      alert('Password updated successfully');
    } catch (error) {
      console.error('Error changing password:', error);
      alert(error.response?.data?.detail || 'Failed to change password');
    }
  };

  const startEdit = (user) => {
    setEditingUser(user.id);
    setFormData({
      username: user.username,
      password: '',
      role: user.role,
      email: user.email || '',
    });
  };

  const getRoleBadge = (role) => {
    const roleColors = {
      admin: 'bg-cyber-red/20 text-cyber-red border-cyber-red/50',
      analyst: 'bg-cyber-yellow/20 text-cyber-yellow border-cyber-yellow/50',
      viewer: 'bg-cyber-cyan/20 text-cyber-cyan border-cyber-cyan/50',
    };
    return (
      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${roleColors[role] || roleColors.viewer}`}>
        {role.toUpperCase()}
      </span>
    );
  };

  const canEdit = (targetUser) => {
    return currentUser?.role === 'admin' || currentUser?.id === targetUser.id;
  };

  const canDelete = () => {
    return currentUser?.role === 'admin';
  };

  if (loading) {
    return (
      <div className="p-8">
        <p className="text-cyber-gray">Loading users...</p>
      </div>
    );
  }

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">User Management</h1>
          <p className="text-cyber-gray">Manage system users and permissions</p>
        </div>
        {currentUser?.role === 'admin' && (
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 px-4 py-2 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-all"
          >
            <Plus className="w-4 h-4" />
            Add User
          </button>
        )}
      </div>

      {/* Users Table */}
      <Card className="p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-cyber-dark/50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Username</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Role</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Email</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Created</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Last Login</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cyber-gray/20">
              {users.length === 0 ? (
                <tr>
                  <td colSpan="6" className="px-6 py-8 text-center text-cyber-gray">
                    No users found
                  </td>
                </tr>
              ) : (
                users.map((user) => (
                  <tr key={user.id} className="hover:bg-cyber-gray/10 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      {editingUser === user.id ? (
                        <input
                          type="text"
                          value={formData.username}
                          onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                          className="px-3 py-1 bg-cyber-darker/60 border border-cyber-gray/30 rounded text-white text-sm w-32"
                        />
                      ) : (
                        <span className="text-sm font-medium text-white">{user.username}</span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {editingUser === user.id ? (
                        <select
                          value={formData.role}
                          onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                          className="px-3 py-1 bg-cyber-darker/60 border border-cyber-gray/30 rounded text-white text-sm"
                          disabled={currentUser?.role !== 'admin'}
                        >
                          <option value="admin">Admin</option>
                          <option value="analyst">Analyst</option>
                          <option value="viewer">Viewer</option>
                        </select>
                      ) : (
                        getRoleBadge(user.role)
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {editingUser === user.id ? (
                        <input
                          type="email"
                          value={formData.email}
                          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                          className="px-3 py-1 bg-cyber-darker/60 border border-cyber-gray/30 rounded text-white text-sm w-48"
                        />
                      ) : (
                        <span className="text-sm text-cyber-gray">{user.email || 'N/A'}</span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                      {user.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                      {user.last_login ? new Date(user.last_login).toLocaleString() : 'Never'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        {editingUser === user.id ? (
                          <>
                            <button
                              onClick={() => handleUpdateUser(user.id)}
                              className="p-1.5 text-cyber-green hover:bg-cyber-green/20 rounded transition-all"
                              title="Save"
                            >
                              <Save className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => {
                                setEditingUser(null);
                                setFormData({ username: '', password: '', role: 'analyst', email: '' });
                              }}
                              className="p-1.5 text-cyber-gray hover:bg-cyber-gray/20 rounded transition-all"
                              title="Cancel"
                            >
                              <X className="w-4 h-4" />
                            </button>
                          </>
                        ) : (
                          <>
                            {canEdit(user) && (
                              <button
                                onClick={() => startEdit(user)}
                                className="p-1.5 text-cyber-yellow hover:bg-cyber-yellow/20 rounded transition-all"
                                title="Edit"
                              >
                                <Edit className="w-4 h-4" />
                              </button>
                            )}
                            {canEdit(user) && (
                              <button
                                onClick={() => setChangingPassword(user.id)}
                                className="p-1.5 text-cyber-cyan hover:bg-cyber-cyan/20 rounded transition-all"
                                title="Change Password"
                              >
                                <Lock className="w-4 h-4" />
                              </button>
                            )}
                            {canDelete() && (
                              <button
                                onClick={() => handleDeleteUser(user.id)}
                                className="p-1.5 text-cyber-red hover:bg-cyber-red/20 rounded transition-all"
                                title="Delete"
                              >
                                <Trash2 className="w-4 h-4" />
                              </button>
                            )}
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Add User Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-cyber-dark border border-cyber-gray/30 rounded-2xl p-6 max-w-md w-full mx-4">
            <h3 className="text-xl font-bold text-white mb-4">Add New User</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Username *</label>
                <input
                  type="text"
                  value={formData.username}
                  onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                />
              </div>
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Password *</label>
                <input
                  type="password"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                />
              </div>
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Role</label>
                <select
                  value={formData.role}
                  onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                >
                  <option value="admin">Admin</option>
                  <option value="analyst">Analyst</option>
                  <option value="viewer">Viewer</option>
                </select>
              </div>
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Email</label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                />
              </div>
              <div className="flex gap-2">
                <button
                  onClick={handleAddUser}
                  className="flex-1 px-4 py-2 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-all"
                >
                  Add User
                </button>
                <button
                  onClick={() => {
                    setShowAddModal(false);
                    setFormData({ username: '', password: '', role: 'analyst', email: '' });
                  }}
                  className="px-4 py-2 bg-cyber-gray/20 text-cyber-gray rounded-lg hover:bg-cyber-gray/30 transition-all"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Change Password Modal */}
      {changingPassword && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-cyber-dark border border-cyber-gray/30 rounded-2xl p-6 max-w-md w-full mx-4">
            <h3 className="text-xl font-bold text-white mb-4">Change Password</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-cyber-gray mb-2">New Password *</label>
                <input
                  type="password"
                  value={passwordForm.newPassword}
                  onChange={(e) => setPasswordForm({ ...passwordForm, newPassword: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                />
              </div>
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Confirm Password *</label>
                <input
                  type="password"
                  value={passwordForm.confirmPassword}
                  onChange={(e) => setPasswordForm({ ...passwordForm, confirmPassword: e.target.value })}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                />
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleChangePassword(changingPassword)}
                  className="flex-1 px-4 py-2 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-all"
                >
                  Update Password
                </button>
                <button
                  onClick={() => {
                    setChangingPassword(null);
                    setPasswordForm({ newPassword: '', confirmPassword: '' });
                  }}
                  className="px-4 py-2 bg-cyber-gray/20 text-cyber-gray rounded-lg hover:bg-cyber-gray/30 transition-all"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Users;

