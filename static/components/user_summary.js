export default {
  template: `
    <div class="container py-4">
      <h2 class="fw-bold mb-4">My Parking Summary</h2>
      <div v-if="summary" class="row">
        <div class="col-md-4 mb-3">
          <div class="card text-center">
            <div class="card-body">
              <h3 class="text-primary">₹{{ summary.total_spent }}</h3>
              <p class="text-muted">Total Spent</p>
            </div>
          </div>
        </div>
        <div class="col-md-4 mb-3">
          <div class="card text-center">
            <div class="card-body">
              <h3 class="text-success">{{ summary.total_reservations }}</h3>
              <p class="text-muted">Total Reservations</p>
            </div>
          </div>
        </div>
        <div class="col-md-4 mb-3">
          <div class="card text-center">
            <div class="card-body">
              <h5 class="text-info">{{ summary.most_used_lot }}</h5>
              <p class="text-muted">Most Used Lot</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
  data() {
    return {
      summary: null
    };
  },
  mounted() {
    this.loadSummary();
  },
  methods: {
    loadSummary() {
      fetch('/api/user/parking_summary', {
        headers: {
          'authentication-token': localStorage.getItem('auth_token')
        }
      })
      .then(res => res.json())
      .then(data => {
        this.summary = data;
      });
    }
  }
};
