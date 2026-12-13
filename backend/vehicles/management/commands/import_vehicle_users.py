"""
Management command to import VehicleUser records from CSV file.
"""
import csv
import logging
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from vehicles.models import VehicleUser

logger = logging.getLogger('vehicles')


class Command(BaseCommand):
    help = 'Import VehicleUser records from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_file',
            type=str,
            help='Path to the CSV file to import'
        )
        parser.add_argument(
            '--skip-header',
            action='store_true',
            help='Skip the first row (header row)',
        )
        parser.add_argument(
            '--update',
            action='store_true',
            help='Update existing records if they exist',
        )

    def handle(self, *args, **options):
        csv_file_path = options['csv_file']
        skip_header = options['skip_header']
        update_existing = options['update']

        try:
            with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                
                if skip_header:
                    next(reader)  # Skip header row
                
                created_count = 0
                updated_count = 0
                error_count = 0
                errors = []
                
                with transaction.atomic():
                    for row_num, row in enumerate(reader, start=2 if skip_header else 1):
                        if len(row) < 5:
                            errors.append(f"Row {row_num}: Insufficient columns (expected at least 5)")
                            error_count += 1
                            continue
                        
                        try:
                            # Expected format: ID, Name, Email, Mobile Number, Vehicle Number, Created At (optional)
                            name = row[1].strip() if len(row) > 1 else ''
                            email = row[2].strip().lower() if len(row) > 2 else ''
                            mobile_number = row[3].strip() if len(row) > 3 else ''
                            vehicle_number = row[4].strip().upper() if len(row) > 4 else ''
                            
                            # Validate required fields
                            if not all([name, email, mobile_number, vehicle_number]):
                                errors.append(f"Row {row_num}: Missing required fields")
                                error_count += 1
                                continue
                            
                            # Check for existing records
                            existing_by_email = VehicleUser.objects.filter(email=email).first()
                            existing_by_vehicle = VehicleUser.objects.filter(vehicle_number=vehicle_number).first()
                            
                            if existing_by_email or existing_by_vehicle:
                                if update_existing:
                                    obj = existing_by_email or existing_by_vehicle
                                    obj.name = name
                                    obj.mobile_number = mobile_number
                                    if not existing_by_vehicle:
                                        obj.vehicle_number = vehicle_number
                                    obj.save()
                                    updated_count += 1
                                else:
                                    errors.append(
                                        f"Row {row_num}: Record with email '{email}' or "
                                        f"vehicle '{vehicle_number}' already exists (use --update to update)"
                                    )
                                    error_count += 1
                                continue
                            
                            # Create new record
                            VehicleUser.objects.create(
                                name=name,
                                email=email,
                                mobile_number=mobile_number,
                                vehicle_number=vehicle_number
                            )
                            created_count += 1
                            
                        except Exception as e:
                            errors.append(f"Row {row_num}: {str(e)}")
                            error_count += 1
                            logger.error(f"Error importing row {row_num}: {str(e)}")
                
                # Print results
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\nImport completed:\n'
                        f'  Created: {created_count}\n'
                        f'  Updated: {updated_count}\n'
                        f'  Errors: {error_count}'
                    )
                )
                
                if errors:
                    self.stdout.write(self.style.WARNING('\nErrors:'))
                    for error in errors[:20]:  # Show first 20 errors
                        self.stdout.write(f'  {error}')
                    if len(errors) > 20:
                        self.stdout.write(f'  ... and {len(errors) - 20} more errors')
                
        except FileNotFoundError:
            raise CommandError(f'CSV file not found: {csv_file_path}')
        except Exception as e:
            raise CommandError(f'Error reading CSV file: {str(e)}')

