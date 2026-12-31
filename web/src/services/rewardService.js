import api from './api';

const rewardService = {
  // Resident: Get balance, tier, and transaction history
  getResidentSummary: async () => {
    const res = await api.get('/resident/rewards');
    return res.data?.data;
  },

  // Resident: Check report eligibility and potential points
  checkEligibility: async (reportId) => {
    const res = await api.get(`/resident/rewards/eligibility/${reportId}`);
    return res.data?.data;
  },

  // Admin: Award or re-evaluate points for a completed report
  adminAwardPoints: async (reportId) => {
    const res = await api.post(`/admin/rewards/award/${reportId}`);
    return res.data?.data;
  },
};

export default rewardService;

