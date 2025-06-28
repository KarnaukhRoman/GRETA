import React, { useState, useEffect } from 'react';
import { Users, Settings, LogOut, Filter, Search } from 'lucide-react';
import { userAPI } from './services/api';
import UserTable from './components/UserTable';
import UserForm from './components/UserForm';
import UserView from './components/UserView';
import './App.css';

function App() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [showView, setShowView] = useState(false);
  const [selectedUser, setSelectedUser] = useState(null);

  // Загрузка пользователей
  const loadUsers = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await userAPI.getAllUsers(statusFilter || null);
      setUsers(response.data);
    } catch (error) {
      console.error('Ошибка при загрузке пользователей:', error);
      setError('Ошибка при загрузке пользователей');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, [statusFilter]);

  // Фильтрация пользователей по поиску
  const filteredUsers = users.filter(user => {
    const searchLower = searchTerm.toLowerCase();
    return (
      user.email.toLowerCase().includes(searchLower) ||
      (user.user_profile?.first_name && user.user_profile.first_name.toLowerCase().includes(searchLower)) ||
      (user.user_profile?.last_name && user.user_profile.last_name.toLowerCase().includes(searchLower)) ||
      (user.user_profile?.phone_number && user.user_profile.phone_number.includes(searchTerm))
    );
  });

  // Обработчики действий
  const handleEdit = (user) => {
    setSelectedUser(user);
    setShowForm(true);
  };

  const handleView = (user) => {
    setSelectedUser(user);
    setShowView(true);
  };

  const handleFormSuccess = () => {
    loadUsers();
  };

  const handleCloseForm = () => {
    setShowForm(false);
    setSelectedUser(null);
  };

  const handleCloseView = () => {
    setShowView(false);
    setSelectedUser(null);
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    // Здесь можно добавить редирект на страницу входа
    alert('Вы вышли из системы');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <Users size={24} className="text-primary-600" />
              <h1 className="text-xl font-semibold text-gray-900">
                Админ-панель GRETA
              </h1>
            </div>
            <div className="flex items-center gap-4">
              <button
                onClick={handleLogout}
                className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
              >
                <LogOut size={20} />
                Выйти
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Filters */}
        <div className="mb-6 flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <Search size={20} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Поиск по email, имени или телефону..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-field pl-10"
            />
          </div>
          <div className="flex items-center gap-2">
            <Filter size={20} className="text-gray-400" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="input-field w-auto"
            >
              <option value="">Все пользователи</option>
              <option value="active">Только активные</option>
              <option value="inactive">Только неактивные</option>
            </select>
          </div>
        </div>

        {/* Content */}
        {loading ? (
          <div className="card text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Загрузка пользователей...</p>
          </div>
        ) : error ? (
          <div className="card text-center py-12">
            <p className="text-red-600 mb-4">{error}</p>
            <button onClick={loadUsers} className="btn-primary">
              Попробовать снова
            </button>
          </div>
        ) : (
          <UserTable
            users={filteredUsers}
            onRefresh={loadUsers}
            onEdit={handleEdit}
            onView={handleView}
          />
        )}

        {/* Статистика */}
        {!loading && !error && (
          <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="card text-center">
              <p className="text-2xl font-bold text-gray-900">{users.length}</p>
              <p className="text-sm text-gray-600">Всего пользователей</p>
            </div>
            <div className="card text-center">
              <p className="text-2xl font-bold text-green-600">
                {users.filter(u => u.is_active).length}
              </p>
              <p className="text-sm text-gray-600">Активных</p>
            </div>
            <div className="card text-center">
              <p className="text-2xl font-bold text-red-600">
                {users.filter(u => !u.is_active).length}
              </p>
              <p className="text-sm text-gray-600">Неактивных</p>
            </div>
          </div>
        )}
      </main>

      {/* Modals */}
      {showForm && (
        <UserForm
          user={selectedUser}
          onClose={handleCloseForm}
          onSuccess={handleFormSuccess}
        />
      )}

      {showView && (
        <UserView
          user={selectedUser}
          onClose={handleCloseView}
        />
      )}
    </div>
  );
}

export default App; 