from rest_framework import serializers
from .models import Payment, Refund
import re
from datetime import date

EXPIRY_RE = re.compile(r'^(0[1-9]|1[0-2])/\d{2}$')
CVV_RE    = re.compile(r'^\d{3,4}$')


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['user', 'status', 'transaction_id', 'created_at', 'updated_at']


class InitiatePaymentSerializer(serializers.Serializer):
    booking_id     = serializers.CharField()
    payment_method = serializers.ChoiceField(choices=['CARD', 'UPI', 'NET_BANKING', 'WALLET'])

    card_number = serializers.CharField(required=False, allow_blank=True)
    card_expiry = serializers.CharField(required=False, allow_blank=True)
    card_cvv    = serializers.CharField(required=False, allow_blank=True)
    card_name   = serializers.CharField(required=False, allow_blank=True)

    upi_id = serializers.CharField(required=False, allow_blank=True)
    bank   = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        method = data.get('payment_method')

        if method == 'CARD':
            number = re.sub(r'\D', '', data.get('card_number', ''))
            expiry = data.get('card_expiry', '').strip()
            cvv    = data.get('card_cvv', '').strip()
            name   = data.get('card_name', '').strip()

            if not name:
                raise serializers.ValidationError({'card_name': 'Name on card is required.'})

            if len(number) != 16:
                raise serializers.ValidationError({'card_number': 'Card number must be exactly 16 digits.'})

            if not EXPIRY_RE.match(expiry):
                raise serializers.ValidationError({'card_expiry': 'Expiry must be in MM/YY format (e.g. 12/28).'})

            exp_month, exp_year = expiry.split('/')
            exp_year_full = 2000 + int(exp_year)
            today = date.today()
            if (exp_year_full, int(exp_month)) < (today.year, today.month):
                raise serializers.ValidationError({'card_expiry': 'This card has expired.'})

            if not CVV_RE.match(cvv):
                raise serializers.ValidationError({'card_cvv': 'CVV must be 3 digits.'})

        elif method == 'UPI':
            upi_id = data.get('upi_id', '').strip()
            if not upi_id or '@' not in upi_id:
                raise serializers.ValidationError({'upi_id': 'Enter a valid UPI ID (e.g. name@bank).'})

        elif method == 'NET_BANKING':
            if not data.get('bank', '').strip():
                raise serializers.ValidationError({'bank': 'Please select a bank.'})

        return data


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = '__all__'
