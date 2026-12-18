// One account-period's activation verification, shared by the payment list and
// the account detail, so the list's evidence badge reads what the detail fetched.
import { getDealerVerification } from '../../api/client.js';

export const dealerVerificationQuery = (dealerId, period) => ({
  queryKey: ['dealer-verification', period, dealerId],
  queryFn: () => getDealerVerification(dealerId, period),
  retry: false,
});
