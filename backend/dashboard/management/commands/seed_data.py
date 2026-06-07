import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from dashboard.models import (
    Business, Campaign, Interaction, Redemption, Review,
    BusinessCustomer, LoyaltyProgram, Route, TeamMember, StampCard
)

class Command(BaseCommand):
    help = 'Seeds the database with realistic dashboard activity for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Ensure we have a user and business
        user, created = User.objects.get_or_create(username='admin', email='admin@qrevents.com')
        if created:
            user.set_password('admin123')
            user.save()
            self.stdout.write(f'Created user: {user.username}')

        business, created = Business.objects.get_or_create(
            owner=user,
            defaults={
                'name': 'La Barra Madrid',
                'address': 'Calle de Argumosa, 12, 28012 Madrid',
                'plan': 'Pro',
                'primary_color': '#3b82f6',
                'website': 'https://labarra.es',
                'description': 'The best tapas in Lavapiés'
            }
        )
        if created:
            self.stdout.write(f'Created business: {business.name}')

        # Ensure owner is in TeamMember
        TeamMember.objects.get_or_create(business=business, user=user, defaults={'role': 'Owner'})

        # 2. Campaigns
        campaigns_data = [
            {'name': 'Happy Hour Friday', 'type': 'event', 'claims': 120, 'target': 200, 'value': 2.0},
            {'name': 'Street Art Discovery', 'type': 'geolocated', 'claims': 45, 'target': 100, 'value': 5.0},
            {'name': 'Weekend Tapas Run', 'type': 'route', 'claims': 89, 'target': 150, 'value': 3.5},
        ]

        campaigns = []
        for data in campaigns_data:
            camp, camp_created = Campaign.objects.get_or_create(
                business=business,
                name=data['name'],
                defaults={
                    'description': f"Join the {data['name']} to win rewards!",
                    'campaign_type': data['type'],
                    'status': 'active',
                    'target_claims': data['target'],
                    'current_claims': data['claims'],
                    'reward_value': data['value'],
                    'expires_at': timezone.now() + timedelta(days=random.randint(5, 30)),
                    'latitude': 40.4080 + (random.random() - 0.5) * 0.01,
                    'longitude': -3.7034 + (random.random() - 0.5) * 0.01,
                }
            )
            campaigns.append(camp)
            if camp_created:
                self.stdout.write(f'Created campaign: {camp.name}')

        # 3. Loyalty Programs
        loyalty, loy_created = LoyaltyProgram.objects.get_or_create(
            business=business,
            name='Coffee Addicts',
            defaults={
                'program_type': 'stamps',
                'target_stamps': 5,
                'reward_description': 'Free speciality coffee after 5 stamps',
                'is_active': True
            }
        )
        if loy_created:
            self.stdout.write(f'Created loyalty program: {loyalty.name}')

        # 4. Routes
        route, route_created = Route.objects.get_or_create(
            business=business,
            name='Lavapiés Art Trail',
            defaults={
                'description': 'Discover the best street art in the neighborhood.',
                'status': 'active',
                'area': 'Lavapiés',
                'checkpoints': ['Mural A', 'Mural B', 'Tabacalera Wall'],
                'reward_description': 'Exclusive Digital Badge',
                'reward_xp': 1000
            }
        )
        if route_created:
            self.stdout.write(f'Created route: {route.name}')

        # 5. Customers and Activity
        customers = []
        for i in range(25):
            customer, _ = BusinessCustomer.objects.get_or_create(
                business=business,
                user_id=f'hunt_user_{i+100}',
                defaults={
                    'visits': random.randint(1, 15),
                    'points': random.randint(50, 1500),
                    'total_spent': random.uniform(10, 200),
                    'segment': random.choice(['new', 'silver', 'gold'])
                }
            )
            customers.append(customer)

            if random.random() > 0.3:
                StampCard.objects.get_or_create(
                    customer=customer,
                    program=loyalty,
                    defaults={'stamps_collected': random.randint(1, 4)}
                )

        # 6. Last 14 days of logs
        today = timezone.now().date()
        for i in range(14):
            date = today - timedelta(days=i)

            # Interactions (Impressions/Scans)
            for _ in range(random.randint(15, 40)):
                camp = random.choice(campaigns)
                Interaction.objects.create(
                    business=business,
                    campaign=camp,
                    interaction_type=random.choice(['scan', 'impression', 'click']),
                    latitude=camp.latitude + (random.random() - 0.5) * 0.005,
                    longitude=camp.longitude + (random.random() - 0.5) * 0.005,
                    timestamp=timezone.make_aware(timezone.datetime.combine(date, timezone.datetime.min.time())) + timedelta(hours=random.randint(0, 23))
                )

            # Redemptions
            for _ in range(random.randint(2, 10)):
                camp = random.choice(campaigns)
                Redemption.objects.create(
                    business=business,
                    customer=random.choice(customers),
                    campaign=camp,
                    reward_name=f"Reward for {camp.name}",
                    reward_value=camp.reward_value,
                    latitude=camp.latitude + (random.random() - 0.5) * 0.002,
                    longitude=camp.longitude + (random.random() - 0.5) * 0.002,
                    timestamp=timezone.make_aware(timezone.datetime.combine(date, timezone.datetime.min.time())) + timedelta(hours=random.randint(0, 23))
                )

        # 7. Reviews
        for i in range(8):
            Review.objects.create(
                business=business,
                customer_name=f"Explorer {i+1}",
                rating=random.randint(4, 5),
                comment=random.choice([
                    "Found a hidden chest right next to the statue!",
                    "Amazing experience, the rewards are actually cool.",
                    "Lavapiés has so much art I didn't know about.",
                    "Quick and easy to claim the voucher.",
                    "The route was well explained."
                ]),
                is_responded=random.choice([True, False])
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded dashboard with 14 days of realistic activity!'))
