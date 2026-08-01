from django.contrib.auth import get_user_model
from rest_framework import serializers

from news.models import Article, Newsletter, Publisher
from api.models import ApprovedArticleLog

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'role',
            'subscriptions_publishers', 'subscriptions_journalists',
        ]
        read_only_fields = ['id']


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = ['id', 'name', 'description', 'editors', 'journalists']


class ArticleSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source='author.username', read_only=True)
    publisher_name = serializers.CharField(source='publisher.name', read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'author', 'author_username',
            'publisher', 'publisher_name', 'created_at', 'approved',
        ]
        read_only_fields = ['id', 'created_at', 'approved', 'author']

    def create(self, validated_data):
        # Journalists always author their own articles.
        request = self.context.get('request')
        if request is not None:
            validated_data['author'] = request.user
        return super().create(validated_data)


class NewsletterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Newsletter
        fields = ['id', 'title', 'description', 'created_at', 'author', 'articles']
        read_only_fields = ['id', 'created_at', 'author']

    def create(self, validated_data):
        request = self.context.get('request')
        if request is not None:
            validated_data['author'] = request.user
        return super().create(validated_data)


class ApprovedArticleLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovedArticleLog
        fields = ['id', 'article_id', 'title', 'author', 'publisher', 'logged_at']
        read_only_fields = ['id', 'logged_at']
