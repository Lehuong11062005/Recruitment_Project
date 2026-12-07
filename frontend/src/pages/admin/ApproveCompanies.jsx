import Icon from '../../components/Icon';
import { API_URL } from '../../config/env';
import { adminService } from '../../services/adminService';
import AdminList from './AdminList';
import StatusBadge from './StatusBadge';

const FIELDS = [
  {
    name: 'verification_status',
    title: 'Trạng thái duyệt',
    options: { PENDING: 'Chờ duyệt', VERIFIED: 'Đã duyệt', REJECTED: 'Từ chối' },
  },
];

const resolveLogoUrl = (url = '') => {
  const trimmed = String(url || '').trim();
  if (!trimmed) return '';
  if (/^https?:\/\//i.test(trimmed)) return trimmed;
  return `${API_URL.replace(/\/$/, '')}${trimmed.startsWith('/') ? '' : '/'}${trimmed}`;
};

const formatDate = (value) => {
  if (!value) return 'Chưa cập nhật';
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? 'Chưa cập nhật'
    : date.toLocaleString('vi-VN', { dateStyle: 'medium', timeStyle: 'short' });
};

export default function ApproveCompanies() {
  return (
    <AdminList
      label="Danh sách doanh nghiệp"
      tableClass="admin-table-companies"
      load={adminService.listCompanies}
      fields={FIELDS}
      searchLabel="Tìm doanh nghiệp hoặc lĩnh vực"
      columns={['Doanh nghiệp', 'Lĩnh vực & Địa chỉ', 'Trạng thái', 'Thao tác']}
      renderCells={(item, runAction, busy, openDetail) => (
        <>
          <td>
            <div className="admin-entity-cell">
              <span className="admin-logo-thumb">
                {item.logo_url ? (
                  <img src={resolveLogoUrl(item.logo_url)} alt={item.name} />
                ) : (
                  <Icon name="building" size={18} />
                )}
              </span>
              <div className="admin-entity-copy">
                <strong>{item.name}</strong>
                <small>{item.website || 'Chưa có website'}</small>
              </div>
            </div>
          </td>
          <td>
            <strong>{item.industry || 'Chưa cập nhật lĩnh vực'}</strong>
            <small>{item.address || 'Chưa cập nhật địa chỉ'}</small>
          </td>
          <td>
            <StatusBadge value={item.verification_status} />
          </td>
          <td>
            <div className="admin-actions">
              <button type="button" className="btn btn-secondary" onClick={openDetail}>
                Xem chi tiết
              </button>
              {item.verification_status !== 'VERIFIED' && (
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={busy}
                  onClick={() => runAction(() => adminService.verifyCompany(item.id, 'VERIFIED'))}
                >
                  Duyệt
                </button>
              )}
              {item.verification_status !== 'REJECTED' && (
                <button
                  type="button"
                  className="btn btn-secondary danger-text"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.verifyCompany(item.id, 'REJECTED'),
                      `Từ chối hồ sơ của ${item.name}?`
                    )
                  }
                >
                  Từ chối
                </button>
              )}
            </div>
          </td>
        </>
      )}
      renderDetailModal={(item, { close, runAction, busy }) => (
        <>
          <div className="admin-modal-header">
            <div className="admin-modal-title-group">
              <span className="admin-logo-thumb admin-logo-thumb-lg">
                {item.logo_url ? (
                  <img src={resolveLogoUrl(item.logo_url)} alt={item.name} />
                ) : (
                  <Icon name="building" size={24} />
                )}
              </span>
              <div>
                <div className="admin-modal-badges">
                  <StatusBadge value={item.verification_status} />
                  {item.industry && <span className="badge badge-gray">{item.industry}</span>}
                </div>
                <h3>{item.name}</h3>
              </div>
            </div>
            <button type="button" className="icon-button" aria-label="Đóng" onClick={close} disabled={busy}>
              <Icon name="x" size={16} />
            </button>
          </div>

          <div className="admin-detail-grid">
            <div>
              <span>Lĩnh vực</span>
              <strong>{item.industry || 'Chưa cập nhật'}</strong>
            </div>
            <div>
              <span>Địa chỉ</span>
              <strong>{item.address || 'Chưa cập nhật'}</strong>
            </div>
            <div>
              <span>Website</span>
              {item.website ? (
                <a href={item.website} target="_blank" rel="noopener noreferrer" className="inline-link">
                  {item.website}
                </a>
              ) : (
                <strong>Chưa cập nhật</strong>
              )}
            </div>
            <div>
              <span>Ngày tạo / cập nhật</span>
              <strong>{formatDate(item.updated_at || item.created_at)}</strong>
            </div>
          </div>

          <div className="admin-detail-section">
            <h4>Mô tả doanh nghiệp</h4>
            <p className="admin-detail-body">{item.description || 'Doanh nghiệp chưa cập nhật mô tả.'}</p>
          </div>

          <div className="admin-modal-footer">
            <button type="button" className="btn btn-secondary" onClick={close} disabled={busy}>
              Đóng
            </button>
            <div className="admin-actions">
              {item.verification_status !== 'REJECTED' && (
                <button
                  type="button"
                  className="btn btn-secondary danger-text"
                  disabled={busy}
                  onClick={() =>
                    runAction(
                      () => adminService.verifyCompany(item.id, 'REJECTED'),
                      `Từ chối hồ sơ của ${item.name}?`
                    )
                  }
                >
                  Từ chối
                </button>
              )}
              {item.verification_status !== 'VERIFIED' && (
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={busy}
                  onClick={() => runAction(() => adminService.verifyCompany(item.id, 'VERIFIED'))}
                >
                  <Icon name="check" size={15} />
                  Phê duyệt doanh nghiệp
                </button>
              )}
            </div>
          </div>
        </>
      )}
    />
  );
}
