import { DynamicModule, Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { TypeOrmModule, TypeOrmModuleAsyncOptions, TypeOrmModuleOptions } from '@nestjs/typeorm';

export interface TypeOrmConfigOptions {
  config?: ConfigService;
  entities: any[];
  migrationsPath: string;
  migrationsDistPath: string;
  databaseEnvKey: string;
}

export function getTypeOrmConfig(options: TypeOrmConfigOptions): TypeOrmModuleOptions {
  const { config = new ConfigService(), entities, migrationsPath, migrationsDistPath, databaseEnvKey } = options;
  const nodeEnv = config.get<string>('NODE_ENV', 'development');
  const isApplication = options.config !== undefined;
  const isProduction = nodeEnv === 'production';
  const isTest = nodeEnv === 'test';
  const testUri = isTest ? config.get<string>('TEST_POSTGRESQL_URI') : undefined;

  const connection = testUri
    ? { url: testUri, logging: false, extra: { connectionTimeoutMillis: 10000 } }
    : {
        host: config.getOrThrow<string>('POSTGRES_HOST'),
        port: Number(config.get<string>('POSTGRES_PORT', '5432')),
        username: config.getOrThrow<string>('POSTGRES_USER'),
        password: config.getOrThrow<string>('POSTGRES_PASSWORD'),
        database: config.getOrThrow<string>(databaseEnvKey),
      };

  return {
    type: 'postgres',
    ...connection,
    entities,
    autoLoadEntities: true,
    synchronize: isApplication && nodeEnv === 'development',
    migrationsRun: isApplication && (isProduction || isTest),
    migrations: [isApplication && isProduction ? migrationsDistPath : migrationsPath],
    migrationsTableName: 'typeorm_migrations',
    migrationsTransactionMode: 'all',
  };
}

@Module({
  imports: [ConfigModule],
})
export class DatabaseTypeOrmModule {
  static forRoot(options: TypeOrmModuleOptions): DynamicModule {
    return {
      module: DatabaseTypeOrmModule,
      imports: [TypeOrmModule.forRoot(options)],
      exports: [TypeOrmModule],
    };
  }

  static forRootAsync(options: TypeOrmModuleAsyncOptions): DynamicModule {
    return {
      module: DatabaseTypeOrmModule,
      imports: [TypeOrmModule.forRootAsync(options)],
      exports: [TypeOrmModule],
    };
  }
}
