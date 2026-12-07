import Icon from '../../components/Icon';
import { useAuth } from '../../hooks/useAuth';
import { adminService } from '../../services/adminService';
import AdminList from './AdminList';
import StatusBadge from './StatusBadge';

const USER_TYPES = { CANDIDATE: 'Ứng viên', RECRUITER: 'Nhà tuyển dụng' };
const ROLES = { USER: 'Người dùng', ADMIN: 'Quản trị viên' };
const FIELDS = [
  { name: 'role', title: 'Vai trò', options: ROLES },
  { name: 'user_type', title: 'Loại tài khoản', options: USER_TYPES },
  { name: 'status', title: 'Trạng thái', options: { ACTIVE: 'Hoạt động', BANNED: 'Đã khóa' } },
];

const initials = (name = '') =>
  name
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((part) => part[0])
    .join('')
    .toUpperCase() || 'U';

const formatDate = (value) => {
  if (!value) return 'Chưa cập nhật';
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? 'Chưa cập nhật'
    : date.toLocaleString('vi-VN', { dateStyle: 'medium', timeStyle: 'short' });
};

export default function ManageUsers() {
  const { user } = useAuth();
  return (
    <AdminList
      label="Danh sách người dùng"
      tableClass="admin-table-users"
      load={adminService.listUsers}
      fields={FIELDS}
      searchLabel="Tìm theo tên hoặc email"
      columns={['Tài khoản', 'Vai trò', 'Loại tài khoản', 'Trạng thái', 'Thao tác']}
      renderCells={(item, runAction, busy, openDetail) => {
        const banned = item.status === 'BANNED';
        return (
          <>
            <td>
              <strong>{item.full_name}</strong>
              <small>{item.email}</small>
            </td>
            <td>{ROLES[item.role] || item.role}</td>
            <td>{USER_TYPES[item.user_type] || '—'}</td>
            <td>
              <StatusBadge value={item.status} />
            </td>
            <td>
              <div className="admin-actions">
                <button type="button" className="btn btn-secondary" onClick={openDetail}>
                  Xem chi tiết
                </button>
                {item.id === user?.id ? (
                  <span className="badge badge-blue">Tài khoản của bạn</span>
                ) : (
                  <button
                    type="button"
                    className={`btn btn-secondary ${banned ? '' : 'danger-text'}`}
                    disabled={busy}
                    onClick={() =>
                      runAction(
                        () => adminService.updateUserStatus(item.id, banned ? 'ACTIVE' : 'BANNED'),
                        banned ? null : `Khóa tài khoản ${item.email}?`
                      )
                    }
                  >
                    {banned ? 'Mở khóa' : 'Khóa'}
                  </button>
                )}
              </div>
            </td>
          </>
        );
      }}
      renderDetailModal={(item, { close, runAction, busy }) => {
        const banned = item.status === 'BANNED';
        const isSelf = item.id === user?.id;
        return (
          <>
            <div className="admin-modal-header">
              <div className="admin-modal-title-group">
                <span className="avatar avatar-blue" style={{ width: '48px', height: '48px', fontSize: '15px' }}>
                  {initials(item.full_name || item.email)}
                </span>
                <div>
                  <div className="admin-modal-badges">
                    <StatusBadge value={item.status} />
                    <span className="badge badge-gray">{ROLES[item.role] || item.role}</span>
                  </div>
                  <h3>{item.full_name}</h3>
                  <p className="muted small" style={{ margin: '2px 0 0' }}>{item.email}</p>
                </div>
              </div>
              <button type="button" className="icon-button" aria-label="Đóng" onClick={close} disabled={busy}>
                <Icon name="x" size={16} />
              </button>
            </div>

            <div className="admin-detail-grid">
              <div>
                <span>Email</span>
                <strong>{item.email}</strong>
              </div>
              <div>
                <span>Số điện thoại</span>
                <strong>{item.phone || 'Chưa cập nhật'}</strong>
              </div>
              <div>
                <span>Vai trò hệ thống</span>
                <strong>{ROLES[item.role] || item.role}</strong>
              </div>
              <div>
                <span>Loại tài khoản</span>
                <strong>{USER_TYPES[item.user_type] || 'Quản trị'}</strong>
              </div>
              <div>
                <span>Ngày tạo</span>
                <strong>{formatDate(item.created_at)}</strong>
              </div>
              <div>
                <span>Cập nhật lần cuối</span>
                <strong>{formatDate(item.updated_at)}</strong>
              </div>
            </div>

            <div className="admin-modal-footer">
              <button type="button" className="btn btn-secondary" onClick={close} disabled={busy}>
                Đóng
              </button>
              {isSelf ? (
                <span className="badge badge-blue">Tài khoản đang đăng nhập</span>
              ) : (
                <button
                  type="button"
                  className={banned ? 'btn btn-primary' : 'btn btn-secondary danger-text'}
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.updateUserStatus(item.id, banned ? 'ACTIVE' : 'BANNED'),
                      banned ? null : `Khóa tài khoản ${item.email}?`
                    )
                  }
                >
                  {banned ? 'Mở khóa tài khoản' : 'Khóa tài khoản'}
                </button>
              )}
            </div>
          </>
        );
      }}
    />
  );
}
