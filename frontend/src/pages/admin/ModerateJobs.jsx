import Icon from '../../components/Icon';
import { adminService } from '../../services/adminService';
import AdminList from './AdminList';
import StatusBadge from './StatusBadge';

const FIELDS = [
  {
    name: 'status',
    title: 'Trạng thái tin',
    options: { OPEN: 'Đang tuyển', CLOSED: 'Đã đóng', HIDDEN: 'Đã ẩn' },
  },
];

const formatDate = (value) => {
  if (!value) return 'Chưa cập nhật';
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? 'Chưa cập nhật'
    : date.toLocaleString('vi-VN', { dateStyle: 'medium', timeStyle: 'short' });
};

const formatSalary = (salary) => {
  if (!salary) return 'Thỏa thuận';
  if (typeof salary === 'string') return salary.trim() || 'Thỏa thuận';
  if (typeof salary === 'object') {
    const currency = salary.currency || 'VND';
    const min = salary.min != null && salary.min !== '' ? Number(salary.min) : null;
    const max = salary.max != null && salary.max !== '' ? Number(salary.max) : null;
    const fmt = (n) => Number(n).toLocaleString('vi-VN');
    if (min && max) return `${fmt(min)} – ${fmt(max)} ${currency}`;
    if (min) return `Từ ${fmt(min)} ${currency}`;
    if (max) return `Đến ${fmt(max)} ${currency}`;
  }
  return 'Thỏa thuận';
};

export default function ModerateJobs() {
  return (
    <AdminList
      label="Danh sách tin tuyển dụng"
      tableClass="admin-table-jobs"
      load={adminService.listJobs}
      fields={FIELDS}
      searchLabel="Tìm theo tiêu đề hoặc địa điểm"
      columns={['Tin tuyển dụng', 'Thông tin nhanh', 'Trạng thái', 'Thao tác']}
      renderCells={(item, runAction, busy, openDetail) => (
        <>
          <td>
            <strong>{item.title}</strong>
            <small>{item.company_name || 'Doanh nghiệp'}</small>
            {item.location && <small>{item.location}</small>}
          </td>
          <td>
            <strong>{formatSalary(item.salary)}</strong>
            <small>{item.level || 'Chưa rõ cấp bậc'}</small>
          </td>
          <td>
            <StatusBadge value={item.status} />
          </td>
          <td>
            <div className="admin-actions">
              <button type="button" className="btn btn-secondary" onClick={openDetail}>
                Xem chi tiết
              </button>
              {item.status === 'HIDDEN' ? (
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.moderateJob(item.id, 'OPEN'),
                      `Hiện lại tin “${item.title}”?`
                    )
                  }
                >
                  Hiện tin
                </button>
              ) : (
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.moderateJob(item.id, 'HIDDEN'),
                      `Ẩn tin “${item.title}”?`
                    )
                  }
                >
                  Ẩn tin
                </button>
              )}
              <button
                type="button"
                className="btn btn-secondary danger-text"
                disabled={busy}
                onClick={() =>
                  runAction(
                    () => adminService.moderateJob(item.id, 'DELETED'),
                    `Xóa mềm tin “${item.title}”? Tin sẽ biến mất khỏi danh sách.`
                  )
                }
              >
                Xóa mềm
              </button>
            </div>
          </td>
        </>
      )}
      renderDetailModal={(item, { close, runAction, busy }) => (
        <>
          <div className="admin-modal-header">
            <div className="admin-modal-title-group">
              <div>
                <div className="admin-modal-badges">
                  <StatusBadge value={item.status} />
                  {item.level && <span className="badge badge-blue">{item.level}</span>}
                </div>
                <h3>{item.title}</h3>
                <p className="muted small" style={{ margin: '4px 0 0' }}>
                  {item.company_name || 'Doanh nghiệp'}
                </p>
              </div>
            </div>
            <button type="button" className="icon-button" aria-label="Đóng" onClick={close} disabled={busy}>
              <Icon name="x" size={16} />
            </button>
          </div>

          <div className="admin-detail-grid">
            <div>
              <span>Địa điểm làm việc</span>
              <strong>{item.location || 'Chưa cập nhật'}</strong>
            </div>
            <div>
              <span>Mức lương</span>
              <strong>{formatSalary(item.salary)}</strong>
            </div>
            <div>
              <span>Cấp bậc</span>
              <strong>{item.level || 'Chưa cập nhật'}</strong>
            </div>
            <div>
              <span>Kinh nghiệm yêu cầu</span>
              <strong>
                {typeof item.experience_required === 'number'
                  ? item.experience_required > 0
                    ? `${item.experience_required} năm`
                    : 'Không yêu cầu'
                  : 'Chưa cập nhật'}
              </strong>
            </div>
            <div>
              <span>Ngày đăng / cập nhật</span>
              <strong>{formatDate(item.updated_at || item.created_at)}</strong>
            </div>
          </div>

          <div className="admin-detail-section">
            <h4>Mô tả công việc</h4>
            <p className="admin-detail-body">{item.description || 'Chưa có mô tả chi tiết.'}</p>
          </div>

          <div className="admin-modal-footer">
            <button type="button" className="btn btn-secondary" onClick={close} disabled={busy}>
              Đóng
            </button>
            <div className="admin-actions">
              {item.status === 'HIDDEN' ? (
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.moderateJob(item.id, 'OPEN'),
                      `Mở lại tin “${item.title}”?`
                    )
                  }
                >
                  Mở lại tin
                </button>
              ) : (
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.moderateJob(item.id, 'HIDDEN'),
                      `Ẩn tin “${item.title}”?`
                    )
                  }
                >
                  Ẩn tin
                </button>
              )}
              <button
                type="button"
                className="btn btn-secondary danger-text"
                disabled={busy}
                onClick={() =>
                  runAction(
                    () => adminService.moderateJob(item.id, 'DELETED'),
                    `Xóa mềm tin “${item.title}”? Tin sẽ biến mất khỏi danh sách.`
                  )
                }
              >
                Xóa mềm
              </button>
            </div>
          </div>
        </>
      )}
    />
  );
}
