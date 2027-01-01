import { DecimalPipe } from '@angular/common';
import { HttpClient, provideHttpClient } from '@angular/common/http';
import { Component, inject, provideZonelessChangeDetection, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

type Field = 'quantity' | 'price' | 'settlement_date';
type Filter = Field | 'all';

interface Mismatch {
  trade_id: string;
  symbol: string;
  field: Field;
  internal: string;
  broker: string;
}

interface MismatchPage {
  rows: Mismatch[];
  page: number;
  page_size: number;
  total: number;
  counts: Record<Field, number>;
  trades_compared: number;
}

@Component({
  selector: 'app-root',
  imports: [DecimalPipe],
  templateUrl: './dashboard.html',
})
class Dashboard {
  private readonly http = inject(HttpClient);
  private request = 0;

  readonly filters: { value: Filter; label: string }[] = [
    { value: 'all', label: 'All types' },
    { value: 'quantity', label: 'Quantity' },
    { value: 'price', label: 'Price' },
    { value: 'settlement_date', label: 'Settlement date' },
  ];
  readonly labels: Record<Field, string> = {
    quantity: 'Quantity',
    price: 'Price',
    settlement_date: 'Settlement date',
  };
  readonly result = signal<MismatchPage | null>(null);
  readonly filter = signal<Filter>('all');
  readonly loading = signal(false);
  readonly error = signal(false);

  constructor() {
    this.load();
  }

  select(value: Filter) {
    this.filter.set(value);
    this.load();
  }

  load(page = 1) {
    const request = ++this.request;
    const activeFilter = this.filter();
    const params = new URLSearchParams({ page: String(page), page_size: '6' });
    if (activeFilter !== 'all') params.set('field', activeFilter);
    this.loading.set(true);
    this.error.set(false);

    this.http.get<MismatchPage>('/api/mismatches?' + params.toString()).subscribe({
      next: result => {
        if (request !== this.request) return;
        this.result.set(result);
        this.loading.set(false);
      },
      error: () => {
        if (request !== this.request) return;
        this.error.set(true);
        this.loading.set(false);
      },
    });
  }
}

bootstrapApplication(Dashboard, {
  providers: [provideHttpClient(), provideZonelessChangeDetection()],
}).catch(console.error);
