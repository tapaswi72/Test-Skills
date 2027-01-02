import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { OrderSearchService } from './order-search.service';

@Component({
  selector: 'app-order-search',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <label for="order-query">Order number</label>
    <input id="order-query" [formControl]="query" />
    <ul>
      <li *ngFor="let order of results">{{ order }}</li>
    </ul>
  `
})
export class OrderSearchComponent implements OnInit {
  private readonly service = inject(OrderSearchService);
  readonly query = new FormControl('', { nonNullable: true });
  results: any[] = [];

  ngOnInit(): void {
    this.query.valueChanges.subscribe(term => {
      this.service.search(term).subscribe(matches => {
        this.results = matches;
      });
    });
  }
}
