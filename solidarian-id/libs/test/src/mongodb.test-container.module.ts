import { DynamicModule, Module } from '@nestjs/common';
import { MongooseModule, getConnectionToken } from '@nestjs/mongoose';
import { MongoDBTestContainer } from '@solidarianid/testing';
import { Connection } from 'mongoose';
import * as os from 'node:os';

@Module({})
export class MongoDBTestModule {
  static async forRoot(): Promise<DynamicModule> {
    const connectionString = process.env.TEST_MONGODB_URI ?? (await MongoDBTestContainer.getInstance().start());

    const module = {
      global: true,
      module: MongoDBTestModule,
      imports: [
        MongooseModule.forRoot(connectionString, {
          autoIndex: true,
          autoCreate: true,
          runtimeAdapters: { os },
        }),
      ],
      providers: [
        {
          provide: 'Connection',
          useFactory: (connection: Connection) => connection,
          inject: [getConnectionToken()],
        },
      ],
      exports: [MongooseModule, 'Connection'],
    };

    return module;
  }
}
